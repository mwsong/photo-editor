const effects = {
    displacement: { enabled: true, opacity: 82, seed: 9 },
    halftone:     { enabled: true, opacity: 48 },
    rotated:      { enabled: true, opacity: 100, seed: 7 },
    glitch:       { enabled: true, opacity: 95, seed: 7 },
    concentric:   { enabled: true, opacity: 100, seed: 3 },
    organic:      { enabled: true, opacity: 100, seed: 12 },
};
//fixed vars 


let selected = "displacement";
let uploadedImage = null;
let renderedImage = null;
let originalImageURL = null;
let pyodide = null;
let renderTimer = null;
let renderQueue = Promise.resolve();


//connects js to html
const buttons = document.querySelectorAll(".effect-button");
const opacitySlider = document.getElementById("opacity");
const seedInput = document.getElementById("seed");
const preview = document.getElementById("preview-image");
const status = document.getElementById("status");
const exportButton = document.getElementById("export");


//load files -> transfers to pyodide
async function loadPythonFile(path) {
    const url = new URL(path, document.baseURI);
    const response = await fetch(url);
    if (!response.ok) {
        throw new Error(`couldn't load file: ${path}`);
    }
    const source = await response.text();
    pyodide.FS.writeFile(
        "/" + path,
        source
    );
}

//init pyodide
async function initializePython() {
    status.textContent = "loading ...";
    pyodide = await loadPyodide();
    status.textContent = "loading packages...";
    await pyodide.loadPackage([
        "numpy",
        "pillow"
    ]);
    pyodide.FS.mkdir("/effects");
    pyodide.FS.mkdir("/engine");
    pyodide.FS.mkdir("/interface");
    pyodide.FS.mkdir("/static");
    
    pyodide.runPython(`
        import sys
        sys.path.insert(0, "/")
    `);

    status.textContent = "loading image engine...";

    await loadPythonFile("interface/settings.py");

    await loadPythonFile("engine/masks.py");
    await loadPythonFile("engine/compositor.py");
    await loadPythonFile("engine/renderer.py");


    await loadPythonFile("effects/concentric.py");
    await loadPythonFile("effects/displacement.py");
    await loadPythonFile("effects/glitch.py");
    await loadPythonFile("effects/halftone.py");
    await loadPythonFile("effects/organic.py");
    await loadPythonFile("effects/rotated.py");

    await loadPythonFile("interface/web_renderer.py");
    await loadPythonFile("static/browser_bridge.py");

    status.textContent = "ready! upload image";
    console.log("Pyodide initialized!");
}


const pythonReady = initializePython();

pythonReady.catch(error => {
    console.error(error);
    status.textContent = "Python failed to load: " + error.message;
});


//toggle on/off
buttons.forEach(button => {
    button.addEventListener("click", () => {
        const name = button.dataset.effect;
        selected = name;
        effects[name].enabled = !effects[name].enabled;
        updateButtons();
        updateControls();
        scheduleRender();
    });

});


function updateButtons() {
    buttons.forEach(button => {
        const name = button.dataset.effect;
        button.classList.toggle(
            "active",
            effects[name].enabled
        );
        button.classList.toggle(
            "selected",
            name === selected
        );
    });
}


// update effect controls
function updateControls() {

    const settings = effects[selected];
    document.getElementById("selected-effect").textContent =
        selected.charAt(0).toUpperCase() + selected.slice(1);
    opacitySlider.value = settings.opacity;

    document.getElementById("opacity-value").textContent =
        settings.opacity + "%";

    const hasSeed = settings.seed !== undefined;

    document.getElementById("seed-control").style.display =
        hasSeed ? "block" : "none";

    if (hasSeed) {
        seedInput.value = settings.seed;
    }

}


// change opacity
opacitySlider.addEventListener("input", () => {
    effects[selected].opacity = Number(opacitySlider.value);
    document.getElementById("opacity-value").textContent =
        opacitySlider.value + "%";
    scheduleRender();

});


//change seed
seedInput.addEventListener("change", () => {
    if (effects[selected].seed === undefined) return;
    const value = Math.max(
        0,
        Math.min(999999, Number(seedInput.value) || 0)
    );
    effects[selected].seed = value;
    seedInput.value = value;
    scheduleRender();
});


//random seed
document.getElementById("randomize").addEventListener("click", () => {
    if (effects[selected].seed === undefined) return;
    const seed = Math.floor(Math.random() * 1000000);
    effects[selected].seed = seed;
    seedInput.value = seed;
    scheduleRender();
});


//upload image
document.getElementById("image-upload").addEventListener(
    "change",
    event => {

        uploadedImage = event.target.files[0];
        if (!uploadedImage) return;
        if (originalImageURL) {
            URL.revokeObjectURL(originalImageURL);
        }
        originalImageURL = URL.createObjectURL(uploadedImage);
        preview.src = originalImageURL;
        renderedImage = null;
        exportButton.disabled = true;

        status.textContent = "Image uploaded. Rendering...";
        scheduleRender(0);
    }
);


//schedule render
function scheduleRender(delay = 250) {

    clearTimeout(renderTimer);
    renderTimer = setTimeout(() => {
        renderQueue = renderQueue
            .then(() => render())
            .catch(error => {
                console.error(error);
                status.textContent = "Render error: " + error.message;
            });

    }, delay);

}

//render
async function render() {

    if (!uploadedImage) return;
    await pythonReady;
    status.textContent = "rendering...";
    const imageBytes = new Uint8Array(
        await uploadedImage.arrayBuffer()
    );

    pyodide.FS.writeFile(
        "/input.png",
        imageBytes
    );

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
    status.textContent = "Rendered successfully.";

}
//export image 
exportButton.addEventListener("click", () => {
    if (!renderedImage) return;
    const link = document.createElement("a");
    link.href = renderedImage;
    link.download = "edited.png";
    link.click();

});

updateButtons();
updateControls();
