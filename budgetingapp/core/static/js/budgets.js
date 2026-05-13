// budgets.js

document.addEventListener("DOMContentLoaded", function () {

const bars = document.querySelectorAll(".bar");

bars.forEach(bar => {

const limit = parseFloat(bar.getAttribute("data-limit"));
const spent = parseFloat(bar.getAttribute("data-spent"));

if (limit && spent) {

let percent = (spent / limit) * 100;

if (percent > 100) percent = 100;

bar.style.width = percent + "%";

}

});

});