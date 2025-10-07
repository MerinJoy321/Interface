/**
 * Mobile Optimization JavaScript
 * Handles touch events, responsive behavior, and mobile-specific features
 */

class MobileOptimizer {
    constructor() {
        this.isMobile = this.detectMobile();
        this.touchStartY = 0;
        this.touchStartX = 0;
        this.lastTouchTime = 0;
        
        this.init();
    }

    init() {
        if (this.isMobile) {
            this.addMobileStyles();
            this.setupTouchEvents();
            this.setupOrientationHandling();
            this.setupViewportHandling();
            this.optimizeForMobile();
        }
    }

    detectMobile() {
        return /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(navigator.userAgent) ||
               window.innerWidth <= 768;
    }

    addMobileStyles() {
        // Add mobile-specific CSS class
        document.body.classList.add('mobile-device');
        
        // Add viewport meta tag if not present
        if (!document.querySelector('meta[name="viewport"]')) {
            const viewport = document.createElement('meta');
            viewport.name = 'viewport';
            viewport.content = 'width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no';
            document.head.appendChild(viewport);
        }
    }

    setupTouchEvents() {
        // Prevent double-tap zoom
        let lastTouchEnd = 0;
        document.addEventListener('touchend', (e) => {
            const now = (new Date()).getTime();
            if (now - lastTouchEnd <= 300) {
                e.preventDefault();
            }
            lastTouchEnd = now;
        }, false);

        // Handle touch start for better button feedback
        document.addEventListener('touchstart', (e) => {
            if (e.target.classList.contains('btn')) {
                e.target.classList.add('btn-touch');
            }
        }, { passive: true });

        // Handle touch end
        document.addEventListener('touchend', (e) => {
            if (e.target.classList.contains('btn')) {
                setTimeout(() => {
                    e.target.classList.remove('btn-touch');
                }, 150);
            }
        }, { passive: true });

        // Handle swipe gestures for navigation
        document.addEventListener('touchstart', (e) => {
            this.touchStartY = e.touches[0].clientY;
            this.touchStartX = e.touches[0].clientX;
            this.lastTouchTime = Date.now();
        }, { passive: true });

        document.addEventListener('touchend', (e) => {
            if (!this.touchStartY || !this.touchStartX) return;

            const touchEndY = e.changedTouches[0].clientY;
            const touchEndX = e.changedTouches[0].clientX;
            const touchTime = Date.now() - this.lastTouchTime;

            const deltaY = this.touchStartY - touchEndY;
            const deltaX = this.touchStartX - touchEndX;

            // Detect swipe gestures
            if (Math.abs(deltaY) > Math.abs(deltaX) && Math.abs(deltaY) > 50 && touchTime < 500) {
                if (deltaY > 0) {
                    this.handleSwipeUp();
                } else {
                    this.handleSwipeDown();
                }
            }

            this.touchStartY = 0;
            this.touchStartX = 0;
        }, { passive: true });
    }

    setupOrientationHandling() {
        // Handle orientation changes
        window.addEventListener('orientationchange', () => {
            setTimeout(() => {
                this.handleOrientationChange();
            }, 100);
        });

        // Handle resize events
        window.addEventListener('resize', () => {
            this.handleResize();
        });
    }

    setupViewportHandling() {
        // Prevent zoom on input focus
        const inputs = document.querySelectorAll('input, textarea, select');
        inputs.forEach(input => {
            input.addEventListener('focus', () => {
                if (this.isMobile) {
                    input.style.fontSize = '16px'; // Prevents zoom on iOS
                }
            });
        });
    }

    optimizeForMobile() {
        // Optimize video containers for mobile
        this.optimizeVideoContainers();
        
        // Optimize map for mobile
        this.optimizeMap();
        
        // Add mobile-specific event listeners
        this.addMobileEventListeners();
        
        // Optimize button layouts
        this.optimizeButtonLayouts();
    }

    optimizeVideoContainers() {
        const videoContainers = document.querySelectorAll('.video-container');
        videoContainers.forEach(container => {
            // Add touch events for video controls
            container.addEventListener('touchstart', (e) => {
                e.preventDefault();
                this.showVideoControls(container);
            }, { passive: false });

            // Hide controls after delay
            container.addEventListener('touchend', () => {
                setTimeout(() => {
                    this.hideVideoControls(container);
                }, 3000);
            });
        });
    }

    optimizeMap() {
        // Disable map dragging on mobile to prevent conflicts with page scrolling
        if (window.roverDashboard && window.roverDashboard.map) {
            window.roverDashboard.map.dragging.disable();
            window.roverDashboard.map.touchZoom.disable();
            window.roverDashboard.map.doubleClickZoom.disable();
            window.roverDashboard.map.scrollWheelZoom.disable();
        }
    }

    addMobileEventListeners() {
        // Add mobile-specific button handlers
        const emergencyButton = document.getElementById('emergency-stop');
        if (emergencyButton) {
            emergencyButton.addEventListener('touchstart', (e) => {
                e.preventDefault();
                this.handleEmergencyTouch();
            }, { passive: false });
        }

        // Add long press detection for important buttons
        this.addLongPressDetection();
    }

    optimizeButtonLayouts() {
        // Make buttons more touch-friendly
        const buttons = document.querySelectorAll('.btn');
        buttons.forEach(button => {
            button.style.minHeight = '44px';
            button.style.minWidth = '44px';
        });

        // Optimize button groups for mobile
        const buttonGroups = document.querySelectorAll('.btn-group-vertical');
        buttonGroups.forEach(group => {
            group.style.width = '100%';
        });
    }

    addLongPressDetection() {
        let longPressTimer;
        const longPressDelay = 1000; // 1 second

        document.addEventListener('touchstart', (e) => {
            if (e.target.classList.contains('btn-danger')) {
                longPressTimer = setTimeout(() => {
                    this.handleLongPress(e.target);
                }, longPressDelay);
            }
        });

        document.addEventListener('touchend', () => {
            clearTimeout(longPressTimer);
        });

        document.addEventListener('touchmove', () => {
            clearTimeout(longPressTimer);
        });
    }

    handleSwipeUp() {
        // Scroll to top of page
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }

    handleSwipeDown() {
        // Scroll to bottom of page
        window.scrollTo({ top: document.body.scrollHeight, behavior: 'smooth' });
    }

    handleOrientationChange() {
        // Refresh map size
        if (window.roverDashboard && window.roverDashboard.map) {
            setTimeout(() => {
                window.roverDashboard.map.invalidateSize();
            }, 100);
        }

        // Adjust video container heights
        this.adjustVideoContainers();
    }

    handleResize() {
        // Update mobile detection
        this.isMobile = this.detectMobile();
        
        if (this.isMobile) {
            this.optimizeForMobile();
        }
    }

    handleEmergencyTouch() {
        // Add haptic feedback if available
        if (navigator.vibrate) {
            navigator.vibrate([200, 100, 200]);
        }

        // Show confirmation with mobile-optimized styling
        this.showMobileConfirmation();
    }

    handleLongPress(button) {
        // Add haptic feedback
        if (navigator.vibrate) {
            navigator.vibrate([100, 50, 100]);
        }

        // Show additional confirmation for dangerous actions
        if (button.id === 'emergency-stop') {
            this.showLongPressConfirmation();
        }
    }

    showVideoControls(container) {
        const overlay = container.querySelector('.video-overlay');
        if (overlay) {
            overlay.style.opacity = '1';
            overlay.style.transition = 'opacity 0.3s ease';
        }
    }

    hideVideoControls(container) {
        const overlay = container.querySelector('.video-overlay');
        if (overlay) {
            overlay.style.opacity = '0.7';
        }
    }

    adjustVideoContainers() {
        const videoContainers = document.querySelectorAll('.video-container');
        const isLandscape = window.innerWidth > window.innerHeight;
        
        videoContainers.forEach(container => {
            if (isLandscape) {
                container.style.height = '100px';
            } else {
                container.style.height = '150px';
            }
        });
    }

    showMobileConfirmation() {
        // Create mobile-optimized confirmation modal
        const modalHtml = `
            <div class="modal fade" id="mobileConfirmModal" tabindex="-1">
                <div class="modal-dialog modal-dialog-centered">
                    <div class="modal-content">
                        <div class="modal-header bg-danger text-white">
                            <h5 class="modal-title">
                                <i class="fas fa-exclamation-triangle"></i> Emergency Stop
                            </h5>
                        </div>
                        <div class="modal-body text-center">
                            <p class="mb-3">Are you sure you want to activate emergency stop?</p>
                            <p class="text-muted small">This will stop all rover operations immediately.</p>
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">
                                Cancel
                            </button>
                            <button type="button" class="btn btn-danger" id="confirmEmergency">
                                <i class="fas fa-stop"></i> Emergency Stop
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `;

        // Remove existing modal
        const existingModal = document.getElementById('mobileConfirmModal');
        if (existingModal) {
            existingModal.remove();
        }

        // Add modal to page
        document.body.insertAdjacentHTML('beforeend', modalHtml);

        // Show modal
        const modal = new bootstrap.Modal(document.getElementById('mobileConfirmModal'));
        modal.show();

        // Handle confirmation
        document.getElementById('confirmEmergency').addEventListener('click', () => {
            modal.hide();
            if (window.roverDashboard) {
                window.roverDashboard.emergencyStop();
            }
        });
    }

    showLongPressConfirmation() {
        // Show additional confirmation for long press
        const alertHtml = `
            <div class="alert alert-warning alert-dismissible fade show position-fixed" 
                 style="top: 20px; left: 20px; right: 20px; z-index: 9999;" role="alert">
                <i class="fas fa-info-circle"></i>
                <strong>Long Press Detected:</strong> Hold for 2 seconds to confirm emergency stop.
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            </div>
        `;

        document.body.insertAdjacentHTML('beforeend', alertHtml);

        // Auto-remove after 3 seconds
        setTimeout(() => {
            const alert = document.querySelector('.alert-warning');
            if (alert) {
                alert.remove();
            }
        }, 3000);
    }
}

// Initialize mobile optimizer when page loads
document.addEventListener('DOMContentLoaded', () => {
    window.mobileOptimizer = new MobileOptimizer();
});

// Handle page visibility changes for mobile
document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible' && window.mobileOptimizer) {
        // Refresh mobile optimizations when page becomes visible
        window.mobileOptimizer.handleResize();
    }
});
