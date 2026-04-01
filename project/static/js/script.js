function updateMetrics(){

fetch("/api/metrics")
.then(res => res.json())
.then(data => {

document.getElementById("total").innerText = data.total
document.getElementById("cars").innerText = data.cars
document.getElementById("trucks").innerText = data.trucks
document.getElementById("buses").innerText = data.buses
document.getElementById("motorcycles").innerText = data.motorcycles

})

}

setInterval(updateMetrics,2000)

updateMetrics()