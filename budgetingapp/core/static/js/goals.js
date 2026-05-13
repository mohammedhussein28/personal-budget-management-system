// goals.js

document.addEventListener("DOMContentLoaded", function () {
    const bars = document.querySelectorAll(".bar");

    bars.forEach(bar => {
        const target = parseFloat(bar.getAttribute("data-target"));
        const saved = parseFloat(bar.getAttribute("data-saved"));

        if (target && saved) {
            let percent = (saved / target) * 100;
            if (percent > 100) percent = 100;
            bar.style.width = percent + "%";
        }
    });

    // Update progress buttons
    const updateBtns = document.querySelectorAll(".update-btn");
    updateBtns.forEach(btn => {
        btn.addEventListener("click", function() {
            const goalCard = this.closest(".goal-card");
            const goalName = goalCard ? goalCard.querySelector("h4").innerText : "this goal";
            const newAmount = prompt(`Enter new saved amount for "${goalName}":`);
            
            if (newAmount && !isNaN(parseFloat(newAmount))) {
                alert(`Progress updated for "${goalName}" to $${parseFloat(newAmount).toFixed(2)}`);
                // You can add logic here to update the UI
            }
        });
    });

    // Delete goal
    const deleteBtns = document.querySelectorAll(".goal-card .delete");
    deleteBtns.forEach(btn => {
        btn.addEventListener("click", function() {
            const goalCard = this.closest(".goal-card");
            const goalName = goalCard ? goalCard.querySelector("h4").innerText : "";
            if (confirm(`Are you sure you want to delete "${goalName}"?`)) {
                goalCard.remove();
                alert(`Goal "${goalName}" deleted`);
            }
        });
    });
});