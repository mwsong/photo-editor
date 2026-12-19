const effects = {
    displacement: { enabled: true, opacity: 82, seed: 9, blend_mode: "normal" },
    halftone:     { enabled: true, opacity: 48, seed: 42, blend_mode: "color_dodge" },
    rotated:      { enabled: true, opacity: 100, seed: 7, blend_mode: "normal" },
    glitch:       { enabled: true, opacity: 95, seed: 8, blend_mode: "normal" },
    concentric:   { enabled: true, opacity: 100, seed: 3, blend_mode: "difference" },
    organic:      { enabled: true, opacity: 100, seed: 12, blend_mode: "difference" }
};
const blendModes = [
    "normal",
    "multiply",
    "screen",
    "difference",
    "color_dodge",
    "add"
];

let uploadedImage = null;
let renderedImage = null;
let originalImageURL = null;
let pyodide = null;
let renderTimer = null;
let renderQueue = Promise.resolve();

const buttons = document.querySelectorAll(".effect-button");
const settingsContainer = document.getElementById("effect-settings");
const preview = document.getElementById("image-preview");
const status = document.getElementById("status");
const exportButton = document.getElementById("export-button");


async function loadPythonFile(path) {
    const url = new URL(path, document.baseURI);
    const response = await fetch(url);
    if (!response.ok) {
        throw new Error(`couldn't load file: ${path}`);
    }
    const source = await response.text();
    pyodide.FS.writeFile("/" + path, source);
}

//initialize Python
async function initializePython() {
    status.textContent = "loading ...";

    pyodide = await loadPyodide();

    status.textContent = "loading packages...";

    await pyodide.loadPackage(["numpy", "pillow", "opencv-python"]);

    pyodide.FS.mkdir("/effects");
    pyodide.FS.mkdir("/engine");
    pyodide.FS.mkdir("/interface");
    pyodide.FS.mkdir("/static");

    pyodide.runPython(`
        import sys
        sys.path.insert(0, "/")
        sys.path.insert(0, "/static")
    `);

    status.textContent = "loading image engine...";

    const pythonFiles = [
        "interface/settings.py",

        "engine/masks.py",
        "engine/compositor.py",
        "engine/renderer.py",

        "effects/concentric.py",
        "effects/displacement.py",
        "effects/glitch.py",
        "effects/halftone.py",
        "effects/organic.py",
        "effects/rotated.py",

        "interface/web_renderer.py",
        "static/browser_bridge.py"
    ];

    for (const path of pythonFiles) {
        await loadPythonFile(path);
    }
    status.textContent = "ready! upload image";
    console.log("Pyodide initialized!");
}
const pythonReady = initializePython();
pythonReady.catch(error => {
    console.error(error);
    status.textContent = "python failed to load: " + error.message;
});

//creates controls for all effects 
function createEffectSettings() {
    //loops through effects the const obj at the top (in key-value pairs)
    for (const [name, settings] of Object.entries(effects)) {
        //creates new div for each effect new container
        const row = document.createElement("div");
        row.className = "effect-setting";
        //html inside elem/container
        row.innerHTML = `
            <div class="sliders">
                <div class="slider-control">
                    <label>opacity</label>
                    <input type="range" min="0" max="100"
                        value="${settings.opacity}" class="opacity-slider">
                </div>

                <div class="slider-control">
                    <label>blend</label>
                    <input type="range" min="0" max="5" step="1"
                        value="${blendModes.indexOf(settings.blend_mode)}"
                        class="blend-slider">
                </div>
            </div>

            <button type="button" class="randomize-seed" aria-label="Randomize seed">
                <img src="static/icons/randomize.png" class="randomize-icon" alt="">
            </button>
        `;

        const slider = row.querySelector(".opacity-slider");
        const blendSlider = row.querySelector(".blend-slider");
        const randomizeButton = row.querySelector(".randomize-seed");
        //whenever user changes the slider
        slider.addEventListener("input", () => {
            settings.opacity = Number(slider.value);
            scheduleRender();
        });
        blendSlider.addEventListener("input", () => {
            settings.blend_mode = blendModes[Number(blendSlider.value)];
            scheduleRender();
        });
        randomizeButton.addEventListener("click", () => {
            settings.seed = Math.floor(Math.random() * 1000000);
            scheduleRender();
        });
        //inserts newly create row inside every time loop runs
        settingsContainer.appendChild(row);
    }
}

//makes effects clickable
buttons.forEach(button => {
    button.addEventListener("click", () => {
        const name = button.dataset.effect;
        effects[name].enabled = !effects[name].enabled;
        updateButtons();
        scheduleRender();
    });
});

//then update visual appearance enabled/turned off
function updateButtons() {
    buttons.forEach(button => {
        const name = button.dataset.effect;
        const enabled = effects[name].enabled;
        button.classList.toggle("active", enabled);
        button.classList.toggle("inactive", !enabled);
        button.setAttribute("aria-pressed", String(enabled));
    });
}



document.getElementById("image-upload").addEventListener(
    "change",
    async event => {
        const file = event.target.files[0];
        if (!file) return;

        try {
            uploadedImage = file;

            const isHEIC =
                file.name.toLowerCase().endsWith(".heic") ||
                file.name.toLowerCase().endsWith(".heif") ||
                file.type === "image/heic" ||
                file.type === "image/heif";

            if (isHEIC) {
                status.textContent = "converting HEIC...";

                const converted = await HeicTo({
                    blob: uploadedImage,
                    type: "image/jpeg",
                    quality: 0.95
                });

                uploadedImage = new File(
                    [converted],
                    "converted.jpg",
                    { type: "image/jpeg" }
                );
            }

            if (!uploadedImage.type.startsWith("image/")) {
                status.textContent = "uh is this an image?";
                return;
            }

            if (originalImageURL) {
                URL.revokeObjectURL(originalImageURL);
            }
            originalImageURL = URL.createObjectURL(uploadedImage);
            preview.src = originalImageURL;
            renderedImage = null;
            exportButton.disabled = true;
            status.textContent = "image uploaded. rendering...";
            scheduleRender(0);

        } catch (error) {
            console.error("Upload error:", error);
            status.textContent = "upload failed:( " + error.message;
        }
    }
);

//image render 
function scheduleRender(delay = 250) {
    clearTimeout(renderTimer); //debouncing
    renderTimer = setTimeout(() => {
        renderQueue = renderQueue
            .then(() => render())
            .catch(error => {
                console.error(error);
                status.textContent = "render error!! " + error.message;
            });
    }, delay);
}
async function render() {

    if (!uploadedImage) return;
    await pythonReady;
    status.textContent = "rendering...";
    const imageBytes = new Uint8Array(
        await uploadedImage.arrayBuffer()
    );

    pyodide.FS.writeFile("/input.png", imageBytes);
    pyodide.FS.writeFile(
        "/settings.json",
        JSON.stringify(effects)
    );
    await pyodide.runPythonAsync(`
        from browser_bridge import render_file
        render_file()
    `);

    const result = pyodide.FS.readFile("/output.png");
    const blob = new Blob(
        [result],
        { type: "image/png" }
    );

    if (renderedImage) {
        URL.revokeObjectURL(renderedImage);
    }
    renderedImage = URL.createObjectURL(blob);
    preview.src = renderedImage;
    exportButton.disabled = false;
}

exportButton.addEventListener("click", () => {
    if (!renderedImage) return;
    const link = document.createElement("a");
    link.href = renderedImage;
    link.download = "edited.png";
    link.click();
});

createEffectSettings();
updateButtons();
