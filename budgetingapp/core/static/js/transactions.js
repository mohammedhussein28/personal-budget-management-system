// transactions.js

document.addEventListener("DOMContentLoaded", function () {
    const searchInput = document.getElementById("searchInput");
    const typeFilter = document.getElementById("typeFilter");
    const categoryFilter = document.getElementById("categoryFilter");
    const tableRows = document.querySelectorAll("#transactionTable tr");
    
    function filterTable() {
        const searchTerm = searchInput ? searchInput.value.toLowerCase() : "";
        const typeValue = typeFilter ? typeFilter.value : "all";
        const categoryValue = categoryFilter ? categoryFilter.value : "all";
        
        tableRows.forEach(row => {
            const text = row.textContent.toLowerCase();
            const type = row.getAttribute("data-type");
            const category = row.getAttribute("data-category");
            
            let show = true;
            
            // Search filter
            if (searchTerm && !text.includes(searchTerm)) {
                show = false;
            }
            
            // Type filter
            if (typeValue !== "all" && type !== typeValue) {
                show = false;
            }
            
            // Category filter
            if (categoryValue !== "all" && category !== categoryValue) {
                show = false;
            }
            
            row.style.display = show ? "" : "none";
        });
    }
    
    // Search input event
    if (searchInput) {
        searchInput.addEventListener("keyup", filterTable);
    }
    
    // Type filter event
    if (typeFilter) {
        typeFilter.addEventListener("change", filterTable);
    }
    
    // Category filter event
    if (categoryFilter) {
        categoryFilter.addEventListener("change", filterTable);
    }
    
    // Edit transaction functionality
    const editButtons = document.querySelectorAll(".action.edit");
    editButtons.forEach(btn => {
        btn.addEventListener("click", function() {
            const row = this.closest("tr");
            if (row) {
                const date = row.cells[0].innerText;
                const category = row.cells[1].innerText;
                const amount = row.cells[2].innerText;
                const description = row.cells[3].innerText;
                alert(`Edit transaction:\nDate: ${date}\nCategory: ${category}\nAmount: ${amount}\nDescription: ${description}`);
            }
        });
    });
    
    // Delete transaction functionality
    const deleteButtons = document.querySelectorAll(".action.delete");
    deleteButtons.forEach(btn => {
        btn.addEventListener("click", function() {
            const row = this.closest("tr");
            if (row) {
                const description = row.cells[3].innerText;
                if (confirm(`Are you sure you want to delete transaction "${description}"?`)) {
                    row.remove();
                    alert("Transaction deleted");
                    filterTable();
                }
            }
        });
    });
    
    // Add transaction button
    const addBtn = document.getElementById("addTransactionBtn");
    if (addBtn) {
        addBtn.addEventListener("click", function() {
            alert("Add Transaction form will open here");
        });
    }
});