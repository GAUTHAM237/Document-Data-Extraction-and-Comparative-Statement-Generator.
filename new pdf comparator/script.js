document.addEventListener("DOMContentLoaded", function () {
    const basePdf = document.getElementById("base_pdf");
    const compareContainer = document.getElementById("compareFiles");
    const addMoreButton = document.getElementById("addMore");
    const pdfForm = document.getElementById("pdfForm");
    const statusMessage = document.getElementById("statusMessage");
    const spinner = document.getElementById("spinner");
    const resultsSection = document.getElementById("results");
    const resultsBody = document.getElementById("resultsBody");
    const startComparison = document.getElementById("startComparison");

    // Scroll to the form container when the "start comparison" button is clicked
    startComparison.addEventListener("click", () => {
        document.querySelector(".form-container").scrollIntoView({ behavior: "smooth" });
    });

    // Display alert when base PDF is selected (optional)
    basePdf.addEventListener("change", (event) => {
        if (event.target.files.length > 0) {
            alert(`Base PDF Selected: ${event.target.files[0].name}`);
        }
    });

    // Add more file input fields for comparison PDFs
    addMoreButton.addEventListener("click", () => {
        const newInput = document.createElement("input");
        newInput.type = "file";
        newInput.name = "compare_pdfs[]"; // Use array syntax for multiple files
        newInput.className = "form-control mb-2";
        newInput.accept = ".pdf";
        newInput.required = true;
        compareContainer.appendChild(newInput);
        console.log("New file input added");
    });

    // Helper function for retrying fetch requests
    async function tryFetch(url, options, retries = 2) {
        for (let i = 0; i < retries; i++) {
            try {
                console.log(`Fetch attempt ${i + 1} to ${url}`);
                const response = await fetch(url, options);
                console.log(`Response status: ${response.status}`);
                // Check for a successful status code
                if (response.ok) {
                    return response;
                } else {
                    const errorText = await response.text();
                    throw new Error(`HTTP error! status: ${response.status}, response: ${errorText}`);
                }
            } catch (error) {
                console.error(`Fetch attempt ${i + 1} failed:`, error);
                if (i === retries - 1) throw error;
                await new Promise(resolve => setTimeout(resolve, 1000 * (i + 1))); // Exponential backoff
            }
        }
    }

    // Handle the form submission
    pdfForm.addEventListener("submit", async (event) => {
        event.preventDefault(); // Prevent default form submission
        statusMessage.style.display = "none";
        spinner.style.display = "block";
        const submitButton = pdfForm.querySelector('button[type="submit"]');
        submitButton.disabled = true;
        submitButton.textContent = "Processing...";

        try {
            // Perform a health check on the server (optional but good practice)
            try {
                const healthCheck = await fetch('http://127.0.0.1:5000/health');
                if (!healthCheck.ok) {
                    throw new Error("Server is not responding. Ensure it is running at http://127.0.0.1:5000.");
                }
            } catch (healthError) {
                throw new Error(`Server health check failed: ${healthError.message}. Ensure the Flask server is running.`);
            }


            const formData = new FormData(pdfForm);
            console.log("Sending POST to http://127.0.0.1:5000/upload");

            // Use the tryFetch helper for the main upload
            const response = await tryFetch('http://127.0.0.1:5000/upload', {
                method: 'POST',
                body: formData
            });

            spinner.style.display = "none";
            const data = await response.json();
            console.log("Response data:", data);

            // The tryFetch already checks for response.ok, but this is a second check based on JSON data structure
            if (data.status === 'error') {
                 throw new Error(data.message || 'An error occurred during processing on the server.');
            }


            // Display results in the table
            resultsBody.innerHTML = "";
            if (data.data && data.data.length > 0) {
                data.data.forEach(row => {
                    const tr = document.createElement("tr");
                    tr.innerHTML = `
                        <td>${row.File1}</td>
                        <td>${row.File2}</td>
                        <td>${row.Key}</td>
                        <td>${row["Similarity Score"] !== undefined && row["Similarity Score"] !== null ? row["Similarity Score"].toFixed(2) : 'N/A'}</td>
                        <td>${row.Data1 || 'N/A'}</td>
                        <td>${row.Data2 || 'N/A'}</td>
                    `;
                    resultsBody.appendChild(tr);
                });
                resultsSection.style.display = "block";
            } else {
                // Hide results table and show a message if no data
                resultsSection.style.display = "none";
                statusMessage.className = "status-message alert alert-warning";
                statusMessage.textContent = data.message || "No comparison data found."; // Use message from server if available
                statusMessage.style.display = "block";
            }

            // Download the CSV file
            if (data.csv) {
                const csvUrl = `http://127.0.0.1:5000/uploads/${data.csv}`;
                console.log("Attempting to download CSV from:", csvUrl);
                // Check if the CSV file exists before attempting download
                const csvCheck = await fetch(csvUrl, { method: 'HEAD' });
                if (csvCheck.ok) {
                     const a = document.createElement('a');
                     a.href = csvUrl;
                     a.download = data.csv; // Set the download filename
                     document.body.appendChild(a);
                     a.click();
                     document.body.removeChild(a);
                      console.log("CSV download initiated.");
                } else {
                     console.warn(`CSV file not found at ${csvUrl}. Skipping download.`);
                }
            }


            statusMessage.className = "status-message alert alert-success";
            statusMessage.textContent = "Comparison completed! Results displayed and CSV downloaded (if available).";
            statusMessage.style.display = "block";

        } catch (error) {
            // Handle any errors that occurred during the process
            spinner.style.display = "none";
            statusMessage.className = "status-message alert alert-danger";
            statusMessage.textContent = `Error: ${error.message}`;
            statusMessage.style.display = "block";
            console.error("An error occurred during report generation:", error);
        } finally {
            // Ensure button is re-enabled regardless of success or failure
            submitButton.disabled = false;
            submitButton.textContent = "Generate Report";
        }
    });
});

STATIC_FOLDER = 'static'
app.config['STATIC_FOLDER'] = STATIC_FOLDER







