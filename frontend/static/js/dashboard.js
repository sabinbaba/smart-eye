// Chart.js and Socket.IO are loaded via CDN in the HTML file
const io = window.io
const socket = io()

let distributionChart, statsChart
let trafficHistory = []
const MAX_TRAFFIC_ROWS = 50

function initCharts() {
  const ctx1 = document.getElementById("distribution-chart").getContext("2d")
  const ctx2 = document.getElementById("stats-chart").getContext("2d")

  const chartColors = {
    BENIGN: "#28a745",
    DDoS: "#dc3545",
    "DoS Hulk": "#ffc107",
    PortScan: "#17a2b8",
  }

  distributionChart = new window.Chart(ctx1, {
    type: "doughnut",
    data: {
      labels: ["BENIGN", "DDoS", "DoS Hulk", "PortScan"],
      datasets: [
        {
          data: [0, 0, 0, 0],
          backgroundColor: [
            chartColors["BENIGN"],
            chartColors["DDoS"],
            chartColors["DoS Hulk"],
            chartColors["PortScan"],
          ],
          borderColor: "#fff",
          borderWidth: 2,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: {
          position: "bottom",
        },
      },
    },
  })

  statsChart = new window.Chart(ctx2, {
    type: "bar",
    data: {
      labels: ["BENIGN", "DDoS", "DoS Hulk", "PortScan"],
      datasets: [
        {
          label: "Traffic Count",
          data: [0, 0, 0, 0],
          backgroundColor: [
            chartColors["BENIGN"],
            chartColors["DDoS"],
            chartColors["DoS Hulk"],
            chartColors["PortScan"],
          ],
          borderRadius: 5,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: {
          display: false,
        },
      },
      scales: {
        y: {
          beginAtZero: true,
        },
      },
    },
  })
}

function updateDashboard(classCounters) {
  const data = [
    classCounters["BENIGN"] || 0,
    classCounters["DDoS"] || 0,
    classCounters["DoS Hulk"] || 0,
    classCounters["PortScan"] || 0,
  ]

  document.getElementById("count-benign").textContent = data[0]
  document.getElementById("count-ddos").textContent = data[1]
  document.getElementById("count-dos-hulk").textContent = data[2]
  document.getElementById("count-portscan").textContent = data[3]

  distributionChart.data.datasets[0].data = data
  distributionChart.update()

  statsChart.data.datasets[0].data = data
  statsChart.update()
}

function addTrafficRow(traffic) {
  trafficHistory.unshift(traffic)
  if (trafficHistory.length > MAX_TRAFFIC_ROWS) {
    trafficHistory.pop()
  }

  const tableBody = document.getElementById("traffic-table-body")
  const row = document.createElement("tr")

  const timestamp = new Date(traffic.timestamp).toLocaleTimeString()
  const labelClass = traffic.is_malicious ? "badge-danger" : "badge-success"
  const labelText = traffic.predicted_label

  row.innerHTML = `
        <td><small>${timestamp}</small></td>
        <td><code>${traffic.src_ip}</code></td>
        <td><code>${traffic.dst_ip}</code></td>
        <td><span class="badge bg-secondary">${traffic.protocol}</span></td>
        <td><span class="badge ${labelClass}">${labelText}</span></td>
        <td><small>${(traffic.confidence * 100).toFixed(1)}%</small></td>
    `

  tableBody.insertBefore(row, tableBody.firstChild)

  while (tableBody.children.length > MAX_TRAFFIC_ROWS) {
    tableBody.removeChild(tableBody.lastChild)
  }
}

function clearTrafficTable() {
  document.getElementById("traffic-table-body").innerHTML = ""
  trafficHistory = []
}

function addAlert(alert) {
  const container = document.getElementById("alerts-container")

  if (container.children.length === 1 && container.children[0].textContent === "No alerts yet...") {
    container.innerHTML = ""
  }

  const alertDiv = document.createElement("div")
  alertDiv.className = "alert alert-danger alert-dismissible fade show m-2"
  alertDiv.innerHTML = `
        <strong>${alert.alert_type}</strong> - ${alert.message}
        <br><small class="text-muted">${new Date(alert.timestamp).toLocaleTimeString()}</small>
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `

  container.insertBefore(alertDiv, container.firstChild)

  while (container.children.length > 10) {
    container.removeChild(container.lastChild)
  }
}

socket.on("connect", () => {
  console.log("Connected to server")
  document.getElementById("status-badge").classList.remove("bg-danger")
  document.getElementById("status-badge").classList.add("bg-success")
})

socket.on("disconnect", () => {
  console.log("Disconnected from server")
  document.getElementById("status-badge").classList.remove("bg-success")
  document.getElementById("status-badge").classList.add("bg-danger")
})

socket.on("stats_update", (data) => {
  updateDashboard(data.class_counters)
})

socket.on("traffic_update", (data) => {
  if (data.traffic) {
    addTrafficRow(data.traffic)
  }
  if (data.class_counters) {
    updateDashboard(data.class_counters)
  }
})

setInterval(() => {
  socket.emit("request_update")
}, 2000)

function loadAlerts() {
  fetch("/api/alerts?limit=10")
    .then((r) => r.json())
    .then((alerts) => {
      alerts.forEach((alert) => addAlert(alert))
    })
}

document.addEventListener("DOMContentLoaded", () => {
  initCharts()
  loadAlerts()
})
