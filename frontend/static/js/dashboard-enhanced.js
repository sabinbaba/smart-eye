// Chart.js and Socket.IO loaded via CDN in HTML, available as global variables

class IDSDashboard {
  constructor() {
    this.socket = window.io
    this.trafficHistory = []
    this.alertHistory = []
    this.maxRows = 50
    this.maxAlerts = 10
    this.charts = {}

    this.init()
  }

  init() {
    this.setupWebSocket()
    this.initCharts()
    this.loadInitialData()
    this.setupEventListeners()
  }

  setupWebSocket() {
    this.socket.on("connect", () => {
      console.log("Connected to server")
      document.getElementById("status-badge").classList.add("connected")
    })

    this.socket.on("disconnect", () => {
      console.log("Disconnected from server")
      document.getElementById("status-badge").classList.remove("connected")
    })

    this.socket.on("stats_update", (data) => {
      this.updateStats(data)
    })

    this.socket.on("traffic_update", (data) => {
      this.addTrafficRow(data.traffic)
      this.updateStats(data)
    })

    this.socket.on("new_alert", (data) => {
      this.addAlert(data)
    })

    setInterval(() => this.socket.emit("request_stats"), 3000)
  }

  initCharts() {
    const chartColors = {
      BENIGN: "#28a745",
      DDoS: "#dc3545",
      "DoS Hulk": "#ffc107",
      PortScan: "#17a2b8",
    }

    // Distribution Pie Chart
    const pieCtx = document.getElementById("distribution-chart").getContext("2d")
    this.charts.pie = new window.Chart(pieCtx, {
      type: "doughnut",
      data: {
        labels: ["BENIGN", "DDoS", "DoS Hulk", "PortScan"],
        datasets: [
          {
            data: [0, 0, 0, 0],
            backgroundColor: Object.values(chartColors),
            borderColor: "#fff",
            borderWidth: 2,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: true,
        plugins: { legend: { position: "bottom" } },
      },
    })

    // Stats Bar Chart
    const barCtx = document.getElementById("stats-chart").getContext("2d")
    this.charts.bar = new window.Chart(barCtx, {
      type: "bar",
      data: {
        labels: ["BENIGN", "DDoS", "DoS Hulk", "PortScan"],
        datasets: [
          {
            label: "Traffic Count",
            data: [0, 0, 0, 0],
            backgroundColor: Object.values(chartColors),
            borderRadius: 5,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: true,
        plugins: { legend: { display: false } },
        scales: { y: { beginAtZero: true } },
      },
    })
  }

  updateStats(data) {
    const counters = data.class_counters

    // Update cards
    document.getElementById("count-benign").textContent = counters["BENIGN"] || 0
    document.getElementById("count-ddos").textContent = counters["DDoS"] || 0
    document.getElementById("count-dos-hulk").textContent = counters["DoS Hulk"] || 0
    document.getElementById("count-portscan").textContent = counters["PortScan"] || 0

    // Update charts
    const chartData = [
      counters["BENIGN"] || 0,
      counters["DDoS"] || 0,
      counters["DoS Hulk"] || 0,
      counters["PortScan"] || 0,
    ]

    this.charts.pie.data.datasets[0].data = chartData
    this.charts.pie.update()

    this.charts.bar.data.datasets[0].data = chartData
    this.charts.bar.update()
  }

  addTrafficRow(traffic) {
    this.trafficHistory.unshift(traffic)
    if (this.trafficHistory.length > this.maxRows) {
      this.trafficHistory.pop()
    }

    const tableBody = document.getElementById("traffic-table-body")
    const row = document.createElement("tr")

    const timestamp = new Date(traffic.timestamp).toLocaleTimeString()
    const labelClass = traffic.is_malicious ? "badge-danger" : "badge-success"

    row.innerHTML = `
            <td><small>${timestamp}</small></td>
            <td><code>${traffic.src_ip}</code></td>
            <td><code>${traffic.dst_ip}</code></td>
            <td><span class="badge bg-secondary">${traffic.protocol}</span></td>
            <td><span class="badge ${labelClass}">${traffic.predicted_label}</span></td>
            <td><small>${(traffic.confidence * 100).toFixed(1)}%</small></td>
        `

    tableBody.insertBefore(row, tableBody.firstChild)

    while (tableBody.children.length > this.maxRows) {
      tableBody.removeChild(tableBody.lastChild)
    }
  }

  addAlert(alert) {
    this.alertHistory.unshift(alert)
    if (this.alertHistory.length > this.maxAlerts) {
      this.alertHistory.pop()
    }

    const container = document.getElementById("alerts-container")

    const alertDiv = document.createElement("div")
    alertDiv.className = `alert alert-${alert.severity === "high" ? "danger" : "warning"} alert-dismissible fade show m-2`
    alertDiv.innerHTML = `
            <strong>${alert.alert_type}</strong> (${(alert.confidence * 100).toFixed(1)}%)
            <br><small>Source: ${alert.src_ip}</small>
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `

    container.insertBefore(alertDiv, container.firstChild)

    while (container.children.length > this.maxAlerts) {
      container.removeChild(container.lastChild)
    }
  }

  loadInitialData() {
    fetch("/api/traffic-history?limit=20")
      .then((r) => r.json())
      .then((traffic) => {
        traffic.reverse().forEach((t) => this.addTrafficRow(t))
      })

    fetch("/api/alerts?limit=5")
      .then((r) => r.json())
      .then((alerts) => {
        alerts.reverse().forEach((a) => this.addAlert(a))
      })
  }

  setupEventListeners() {
    const clearBtn = document.getElementById("clear-traffic")
    if (clearBtn) {
      clearBtn.addEventListener("click", () => {
        document.getElementById("traffic-table-body").innerHTML = ""
        this.trafficHistory = []
      })
    }

    const exportBtn = document.getElementById("export-data")
    if (exportBtn) {
      exportBtn.addEventListener("click", () => {
        this.exportData()
      })
    }
  }

  exportData() {
    const data = {
      traffic: this.trafficHistory,
      alerts: this.alertHistory,
      timestamp: new Date().toISOString(),
    }

    const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" })
    const url = URL.createObjectURL(blob)
    const a = document.createElement("a")
    a.href = url
    a.download = `ids-data-${Date.now()}.json`
    a.click()
  }
}

// Initialize dashboard when DOM is ready
document.addEventListener("DOMContentLoaded", () => {
  new IDSDashboard()
})
