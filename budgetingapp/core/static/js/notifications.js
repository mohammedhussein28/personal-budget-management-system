// notifications.js

document.addEventListener("DOMContentLoaded", function () {
    
    // Mark all as read button
    const markAllBtn = document.getElementById("markAll");
    
    if (markAllBtn) {
        markAllBtn.addEventListener("click", function() {
            const unreadNotifications = document.querySelectorAll(".notification.unread");
            
            unreadNotifications.forEach(notification => {
                notification.classList.remove("unread");
            });
            
            // Update unread count badge in topbar
            const unreadCount = document.querySelectorAll(".notification.unread").length;
            const badge = document.querySelector(".notification-bell .badge");
            if (badge) {
                if (unreadCount > 0) {
                    badge.innerText = unreadCount;
                } else {
                    badge.style.display = "none";
                }
            }
            
            // Update the unread count text in header
            const unreadCountText = document.querySelector(".unread-count");
            if (unreadCountText) {
                unreadCountText.innerHTML = `<span class="material-icons">notifications_active</span> ${unreadCount} unread notifications`;
            }
            
            // Show success message
            showToast("All notifications marked as read");
        });
    }

    // Mark individual notification as read
    const markButtons = document.querySelectorAll(".notification .actions .mark");
    markButtons.forEach(btn => {
        btn.addEventListener("click", function(e) {
            e.stopPropagation();
            const notification = this.closest(".notification");
            if (notification) {
                notification.classList.remove("unread");
                
                // Update counts
                updateNotificationCounts();
                showToast("Notification marked as read");
            }
        });
    });

    // Delete individual notification
    const deleteButtons = document.querySelectorAll(".notification .actions .delete");
    deleteButtons.forEach(btn => {
        btn.addEventListener("click", function(e) {
            e.stopPropagation();
            const notification = this.closest(".notification");
            if (notification) {
                const notificationText = notification.querySelector(".message p")?.innerText || "";
                if (confirm(`Delete notification: "${notificationText}"?`)) {
                    notification.remove();
                    updateNotificationCounts();
                    showToast("Notification deleted");
                    
                    // Show empty state if no notifications
                    checkEmptyState();
                }
            }
        });
    });
    
    // Update notification counts function
    function updateNotificationCounts() {
        const unreadCount = document.querySelectorAll(".notification.unread").length;
        const totalCount = document.querySelectorAll(".notification").length;
        
        // Update topbar badge
        const badge = document.querySelector(".notification-bell .badge");
        if (badge) {
            if (unreadCount > 0) {
                badge.innerText = unreadCount;
                badge.style.display = "inline-block";
            } else {
                badge.style.display = "none";
            }
        }
        
        // Update header count
        const unreadCountText = document.querySelector(".unread-count");
        if (unreadCountText) {
            unreadCountText.innerHTML = `<span class="material-icons">notifications_active</span> ${unreadCount} unread notifications`;
        }
    }
    
    // Show toast message
    function showToast(message) {
        // Create toast element if it doesn't exist
        let toast = document.querySelector(".toast-message");
        if (!toast) {
            toast = document.createElement("div");
            toast.className = "toast-message";
            document.body.appendChild(toast);
            
            // Add toast styles
            toast.style.cssText = `
                position: fixed;
                bottom: 30px;
                right: 30px;
                background: #1a1a2e;
                color: white;
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 13px;
                z-index: 1000;
                opacity: 0;
                transition: opacity 0.3s ease;
                pointer-events: none;
            `;
        }
        
        toast.textContent = message;
        toast.style.opacity = "1";
        
        setTimeout(() => {
            toast.style.opacity = "0";
        }, 2000);
    }
    
    // Check empty state
    function checkEmptyState() {
        const notificationList = document.querySelector(".notification-list");
        const notifications = document.querySelectorAll(".notification");
        
        if (notifications.length === 0 && notificationList) {
            notificationList.innerHTML = `
                <div class="empty-state">
                    <span class="material-icons">notifications_off</span>
                    <p>No notifications to display</p>
                </div>
            `;
        }
    }
});