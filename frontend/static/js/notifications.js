class NotificationManager {
  constructor() {
    this.notifications = []
    this.setupBrowserNotifications()
  }

  setupBrowserNotifications() {
    if ("Notification" in window && Notification.permission === "default") {
      Notification.requestPermission()
    }
  }

  showNotification(title, options = {}) {
    if ("Notification" in window && Notification.permission === "granted") {
      new Notification(title, {
        icon: "/static/images/alert-icon.png",
        badge: "/static/images/badge.png",
        ...options,
      })
    }
  }

  showAlert(message, severity = "warning") {
    const classes = {
      high: "alert-danger",
      medium: "alert-warning",
      low: "alert-info",
    }

    const alertDiv = document.createElement("div")
    alertDiv.className = `alert ${classes[severity] || "alert-warning"} alert-dismissible fade show position-fixed`
    alertDiv.style.cssText = "top: 80px; right: 20px; z-index: 9999; max-width: 400px;"
    alertDiv.innerHTML = `
            <i class="fas fa-exclamation-triangle me-2"></i>
            <strong>${severity.toUpperCase()}</strong>
            <p class="mb-0">${message}</p>
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `

    document.body.appendChild(alertDiv)

    setTimeout(() => alertDiv.remove(), 10000)

    this.notifications.push(alertDiv)
  }

  playSound(soundFile = "/static/sounds/alert.mp3") {
    const audio = new Audio(soundFile)
    audio.play().catch((e) => console.log("Could not play sound:", e))
  }
}

// Initialize notification manager
const notificationManager = new NotificationManager()

// Declare the socket variable
let socket

// Listen for alerts via WebSocket (socket initialized elsewhere)
if (typeof socket !== "undefined") {
  socket.on("new_alert", (data) => {
    const message = `${data.alert_type} detected from ${data.src_ip} with ${(data.confidence * 100).toFixed(1)}% confidence`

    notificationManager.showNotification("IDS Alert", {
      body: message,
      tag: "ids-alert",
      requireInteraction: true,
    })

    notificationManager.showAlert(message, data.severity || "high")

    if (data.severity === "high") {
      notificationManager.playSound()
    }
  })
}
