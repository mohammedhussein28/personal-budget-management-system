// categories.js

document.addEventListener("DOMContentLoaded", function () {
    const deleteButtons = document.querySelectorAll(".action.delete");

    deleteButtons.forEach(btn => {
        btn.addEventListener("click", function(e) {
            const row = this.closest("tr");
            const categoryName = row ? row.cells[0].innerText : "this category";
            if (confirm(`Are you sure you want to delete "${categoryName}"?`)) {
                if (row) {
                    row.remove();
                }
                alert(`Category "${categoryName}" deleted`);
            }
        });
    });

    // Edit functionality
    const editButtons = document.querySelectorAll(".action.edit");
    editButtons.forEach(btn => {
        btn.addEventListener("click", function(e) {
            const row = this.closest("tr");
            const categoryName = row ? row.cells[0].innerText : "";
            const newName = prompt("Edit category name:", categoryName);
            if (newName && newName.trim() !== "" && row) {
                row.cells[0].innerText = newName.trim();
                alert(`Category updated to "${newName.trim()}"`);
            }
        });
    });
});