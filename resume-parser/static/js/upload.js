document.addEventListener("DOMContentLoaded", () => {
    const dropZone = document.getElementById("dropZone");
    const fileInput = document.getElementById("resumeFile");
    const fileName = document.getElementById("fileName");
    const submitBtn = document.getElementById("submitBtn");
    if (!dropZone || !fileInput) return;
    dropZone.addEventListener("click", (e) => { if (e.target.tagName !== "BUTTON") fileInput.click(); });
    fileInput.addEventListener("change", () => {
        if (fileInput.files.length) { fileName.textContent = fileInput.files[0].name; submitBtn.disabled = false; }
    });
    ["dragenter", "dragover"].forEach((evt) => dropZone.addEventListener(evt, (e) => { e.preventDefault(); dropZone.classList.add("dragover"); }));
    ["dragleave", "drop"].forEach((evt) => dropZone.addEventListener(evt, (e) => { e.preventDefault(); dropZone.classList.remove("dragover"); }));
    dropZone.addEventListener("drop", (e) => {
        const files = e.dataTransfer.files;
        if (files.length && files[0].name.toLowerCase().endsWith(".pdf")) {
            fileInput.files = files; fileName.textContent = files[0].name; submitBtn.disabled = false;
        }
    });
});
