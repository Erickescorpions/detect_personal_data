document.addEventListener("DOMContentLoaded", function () {
    const form = document.querySelector(".upload-form");
    const fileInput = document.getElementById("file");
    const fileName = document.getElementById("fileName");
    const submitButton = document.getElementById("submitBtn");
    const processingMessage = document.getElementById("processingMessage");
    const errorBox = document.getElementById("errorBox");

    checkIfJobInProgress();

    fileInput.addEventListener("change", () => {
        if (fileInput.files.length > 0) {
            setFilename(fileInput.files[0].name);
            fileName.classList.remove("hidden");
            submitButton.disabled = false;
        } else {
            fileName.classList.add("hidden");
            submitButton.disabled = true;
        }
    });

    form.addEventListener("submit", function (event) {
        event.preventDefault();

        if (!fileInput.files.length) return;

        const formData = new FormData(form);

        submitButton.disabled = true;
        processingMessage.classList.remove("hidden");
        errorBox.classList.add("hidden");

        fetch(`${BASE_URL}/ig/analize`, {
            method: "POST",
            body: formData
        })
            .then(res => res.json())
            .then(data => {
                saveStatus(data.job_id, 'ig', fileInput.files[0].name);
                checkStatus(data.job_id);
            })
            .catch(() => {
                alert("No fue posible enviar el archivo. Intenta nuevamente.");
                submitButton.disabled = false;
                processingMessage.classList.add("hidden");
            });
    });

    function checkStatus(jobId) {
        fetch(`${BASE_URL}/ig/status/${jobId}`)
            .then(res => res.json())
            .then(data => {
                if (data.status === "done") {
                    removeStatus();
                    window.location.href = `${BASE_URL}/ig/ubicacion-especifica/${jobId}`;
                } else if (data.status === "processing") {
                    setTimeout(() => checkStatus(jobId), 10000);
                } else if (data.status === "error") {
                    removeStatus();
                    showError(data);
                    resetForm();
                }
            })
            .catch(() => {
                showError({
                    error_message: "Error al consultar el estado del proceso."
                });
                resetForm();
            });
    }

    function saveStatus(jobId, type, file) {
        localStorage.setItem("jobId", jobId);
        localStorage.setItem("jobType", type);
        localStorage.setItem("filename", fileInput.files[0].name);
    }

    function removeStatus() {
        localStorage.removeItem("jobId");
        localStorage.removeItem("jobType");
        localStorage.removeItem("filename");
    }

    function checkIfJobInProgress() {
        const jobId = localStorage.getItem("jobId");
        const jobType = localStorage.getItem("jobType");
        const filename = localStorage.getItem("filename");

        if (jobId && jobType === 'ig') {
            processingMessage.classList.remove("hidden");
            submitButton.disabled = true;
            checkStatus(jobId);
        }

        if (filename) {
            setFilename(filename);
            fileName.classList.remove("hidden");
            submitButton.disabled = false;
        }
    }

    function resetForm() {
        submitButton.disabled = false;
        processingMessage.classList.add("hidden");
        fileName.classList.add("hidden");
    }

    function setFilename(filename) {
        fileName.textContent = `Archivo seleccionado: ${filename}`;
    }

    function showError(data) {
        let message = data.error_message || "Ocurrió un error inesperado.";

        errorBox.textContent = message;
        errorBox.classList.remove("hidden");
    }
});