class Analytics {
  constructor() {
    this.baseUrl = "/api"
    this.init()
  }

  init() {
    this.loadMetrics()
    this.loadTopSources()
    this.loadTopDestinations()
    this.loadAttackTimeline()
  }

  async loadMetrics() {
    try {
      const timeRange = document.getElementById("time-range") ? document.getElementById("time-range").value : 3600
      const res = await fetch(`${this.baseUrl}/statistics?time_range=${timeRange}`)
      const data = await res.json()

      this.updateMetrics(data)
    } catch (e) {
      console.error("Error loading metrics:", e)
    }
  }

  updateMetrics(data) {
    let total = 0,
      threats = 0

    data.forEach((stat) => {
      total += stat.count || 0
      if (stat.predicted_label !== "BENIGN") {
        threats += stat.count || 0
      }
    })

    const totalEl = document.getElementById("metric-total")
    const threatsEl = document.getElementById("metric-threats")
    const rateEl = document.getElementById("metric-rate")

    if (totalEl) totalEl.textContent = total
    if (threatsEl) threatsEl.textContent = threats
    if (rateEl) rateEl.textContent = ((threats / total) * 100 || 0).toFixed(1) + "%"
  }

  async loadTopSources() {
    try {
      const res = await fetch(`${this.baseUrl}/top-sources`)
      const sources = await res.json()

      const tbody = document.querySelector("#top-sources-table tbody")
      if (!tbody) return
      tbody.innerHTML = ""

      sources.forEach((src) => {
        const row = tbody.insertRow()
        row.innerHTML = `
                    <td><code>${src.src_ip}</code></td>
                    <td>${src.packet_count}</td>
                    <td><span class="badge bg-danger">${src.malicious_count}</span></td>
                `
      })
    } catch (e) {
      console.error("Error loading sources:", e)
    }
  }

  async loadTopDestinations() {
    try {
      const res = await fetch(`${this.baseUrl}/top-destinations`)
      const dests = await res.json()

      const tbody = document.querySelector("#top-dests-table tbody")
      if (!tbody) return
      tbody.innerHTML = ""

      dests.forEach((dst) => {
        const row = tbody.insertRow()
        row.innerHTML = `
                    <td><code>${dst.dst_ip}</code></td>
                    <td>${dst.packet_count}</td>
                    <td><span class="badge bg-danger">${dst.malicious_count}</span></td>
                `
      })
    } catch (e) {
      console.error("Error loading destinations:", e)
    }
  }

  async loadAttackTimeline() {
    try {
      const res = await fetch(`${this.baseUrl}/attack-timeline`)
      const attacks = await res.json()

      const tbody = document.querySelector("#attacks-table tbody")
      if (!tbody) return
      tbody.innerHTML = ""

      attacks.forEach((attack) => {
        const row = tbody.insertRow()
        const time = new Date(attack.time).toLocaleString()
        row.innerHTML = `
                    <td><small>${time}</small></td>
                    <td><span class="badge bg-danger">${attack.attack_type}</span></td>
                    <td><code>${attack.src_ip}</code></td>
                    <td><code>${attack.dst_ip}</code></td>
                    <td>${(attack.confidence * 100).toFixed(1)}%</td>
                `
      })
    } catch (e) {
      console.error("Error loading timeline:", e)
    }
  }

  downloadReport(report, name) {
    const json = JSON.stringify(report, null, 2)
    const blob = new Blob([json], { type: "application/json" })
    const url = URL.createObjectURL(blob)
    const a = document.createElement("a")
    a.href = url
    a.download = `${name}_${Date.now()}.json`
    a.click()
  }
}

document.addEventListener("DOMContentLoaded", () => {
  new Analytics()
})
