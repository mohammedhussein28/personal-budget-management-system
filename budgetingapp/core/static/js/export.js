// export.js

document.addEventListener("DOMContentLoaded", function () {
    // Individual export buttons
    const exportBtns = document.querySelectorAll(".export-btn");
    
    exportBtns.forEach(btn => {
        btn.addEventListener("click", function(e) {
            const card = this.closest(".export-card");
            let exportType = "";
            
            if (card) {
                const title = card.querySelector("h4");
                if (title) {
                    exportType = title.innerText;
                }
            }
            
            alert(`Exporting ${exportType}...\nFile will be downloaded shortly.`);
            
            // Simulate download (you can replace with actual export logic)
            setTimeout(() => {
                console.log(`${exportType} exported successfully`);
            }, 500);
        });
    });

    // Export All button
    const exportAllBtn = document.querySelector(".export-all-btn");
    if (exportAllBtn) {
        exportAllBtn.addEventListener("click", function() {
            alert("Exporting all data...\nThis may take a few moments.");
            
            // Simulate export
            setTimeout(() => {
                alert("All data exported successfully!");
            }, 1000);
        });
    }
});