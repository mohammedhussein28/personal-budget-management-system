// PIE CHART

new Chart(
document.getElementById("pieChart"),
{
type: "pie",

data: {

labels: [

"Food & Dining",

"Transportation",

"Shopping",

"Utilities",

"Entertainment",

"Health & Fitness"

],

datasets: [{

data: [41, 12, 22, 15, 7, 4],

backgroundColor: [

"#ef4444",

"#f59e0b",

"#8b5cf6",

"#10b981",

"#06b6d4",

"#ec4899"

],

borderWidth: 0

}]

},

options: {

plugins: {

legend: {

position: "bottom"

}

}

}

}

);




// BAR CHART

new Chart(
document.getElementById("barChart"),
{
type: "bar",

data: {

labels: ["Jan", "Feb", "Mar", "Apr"],

datasets: [

{

label: "Income",

data: [5000, 5200, 5800, 5100],

backgroundColor: "#10b981"

},

{

label: "Expenses",

data: [3000, 2900, 3200, 3100],

backgroundColor: "#ef4444"

}

]

},

options: {

responsive: true,

plugins: {

legend: {

position: "bottom"

}

},

scales: {

y: {

beginAtZero: true

}

}

}

}

);




// LINE CHART

new Chart(
document.getElementById("lineChart"),
{
type: "line",

data: {

labels: [

"Week 1",

"Week 2",

"Week 3",

"Week 4"

],

datasets: [

{

label: "Spending",

data: [750, 850, 680, 900],

borderColor: "#10b981",

backgroundColor: "#10b981",

fill: false,

tension: 0.4,

pointRadius: 4

}

]

},

options: {

plugins: {

legend: {

position: "bottom"

}

},

scales: {

y: {

beginAtZero: true

}

}

}

}

);