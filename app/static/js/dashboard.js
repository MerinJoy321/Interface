/**
 * Underwater Rover Interface Dashboard JavaScript
 * Handles real-time communication, controls, and data visualization
 */

class RoverDashboard {
    constructor() {
        this.socket = null;
        this.map = null;
        this.marker = null;
        this.isConnected = false;
        this.telemetryData = {};
        this.sampleCount = 0;
        this.telemetryCount = 0;
        
        this.init();
    }

    init() {
        this.initializeSocket();
        this.initializeMap();
        this.initializeEventListeners();
        this.startClock();
        this.loadInitialData();
    }

    initializeSocket() {
        // Connect to WebSocket
        this.socket = io();
        
        this.socket.on('connect', () => {
            console.log('Connected to server');
            this.isConnected = true;
            this.updateConnectionStatus(true);
            this.socket.emit('request_telemetry');
            this.socket.emit('request_status');
        });

        this.socket.on('disconnect', () => {
            console.log('Disconnected from server');
            this.isConnected = false;
            this.updateConnectionStatus(false);
        });

        this.socket.on('telemetry_data', (data) => {
            this.updateTelemetry(data.data);
        });

        this.socket.on('position_update', (data) => {
            this.updatePosition(data);
        });

        this.socket.on('battery_update', (data) => {
            this.updateBattery(data);
        });

        this.socket.on('status_update', (data) => {
            this.updateSystemStatus(data);
        });

        this.socket.on('system_alert', (data) => {
            this.showAlert(data.message, data.severity);
        });

        this.socket.on('error', (data) => {
            this.showAlert(data.message, 'danger');
        });
    }

    initializeMap() {
        // Initialize Leaflet map
        this.map = L.map('map').setView([0, 0], 2);
        
        // Add OpenStreetMap tiles
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors'
        }).addTo(this.map);

        // Add rover marker
        this.marker = L.marker([0, 0], {
            icon: L.divIcon({
                className: 'rover-marker',
                html: '<i class="fas fa-robot" style="color: #007bff; font-size: 24px;"></i>',
                iconSize: [30, 30],
                iconAnchor: [15, 15]
            })
        }).addTo(this.map);

        // Add sample collection markers layer
        this.sampleMarkers = L.layerGroup().addTo(this.map);
    }

    initializeEventListeners() {
        // Video controls
        document.getElementById('start-video').addEventListener('click', () => {
            this.socket.emit('start_video');
        });

        document.getElementById('stop-video').addEventListener('click', () => {
            this.socket.emit('stop_video');
        });

        // Sample collection controls
        document.getElementById('trigger-syringe1').addEventListener('click', () => {
            this.triggerSyringe(1);
        });

        document.getElementById('trigger-syringe2').addEventListener('click', () => {
            this.triggerSyringe(2);
        });

        // Robotic arm controls
        document.getElementById('open-arm').addEventListener('click', () => {
            this.controlArm('open');
        });

        document.getElementById('close-arm').addEventListener('click', () => {
            this.controlArm('close');
        });

        // Light controls
        document.getElementById('lights-on').addEventListener('click', () => {
            this.controlLights('on');
        });

        document.getElementById('lights-off').addEventListener('click', () => {
            this.controlLights('off');
        });

        // Emergency stop
        document.getElementById('emergency-stop').addEventListener('click', () => {
            this.emergencyStop();
        });

        // Data logging controls
        document.getElementById('start-logging').addEventListener('click', () => {
            this.socket.emit('start_logging');
        });

        document.getElementById('stop-logging').addEventListener('click', () => {
            this.socket.emit('stop_logging');
        });

        // Export and view logs
        document.getElementById('export-data').addEventListener('click', () => {
            this.exportData();
        });

        document.getElementById('view-logs').addEventListener('click', () => {
            this.viewLogs();
        });
    }

    startClock() {
        setInterval(() => {
            const now = new Date();
            document.getElementById('current-time').textContent = now.toLocaleTimeString();
        }, 1000);
    }

    async loadInitialData() {
        try {
            // Load system status
            const statusResponse = await fetch('/api/status');
            const statusData = await statusResponse.json();
            if (statusData.success) {
                this.updateSystemStatus(statusData.data);
            }

            // Load sample history
            const samplesResponse = await fetch('/api/logs/samples?limit=10');
            const samplesData = await samplesResponse.json();
            if (samplesData.success) {
                this.sampleCount = samplesData.count;
                this.updateSampleCount();
            }

            // Load telemetry history
            const telemetryResponse = await fetch('/api/logs/telemetry?limit=10');
            const telemetryData = await telemetryResponse.json();
            if (telemetryData.success) {
                this.telemetryCount = telemetryData.count;
                this.updateTelemetryCount();
            }

        } catch (error) {
            console.error('Error loading initial data:', error);
        }
    }

    updateConnectionStatus(connected) {
        const statusElement = document.getElementById('connection-status');
        if (connected) {
            statusElement.textContent = 'Connected';
            statusElement.className = 'badge bg-success me-2';
        } else {
            statusElement.textContent = 'Disconnected';
            statusElement.className = 'badge bg-danger me-2';
        }
    }

    updateTelemetry(data) {
        this.telemetryData = data;
        
        if (data.position) {
            document.getElementById('latitude').textContent = data.position.latitude?.toFixed(6) || '--';
            document.getElementById('longitude').textContent = data.position.longitude?.toFixed(6) || '--';
            document.getElementById('depth').textContent = data.position.depth?.toFixed(2) || '--';
            document.getElementById('heading').textContent = data.position.heading?.toFixed(1) || '--';
        }

        if (data.battery) {
            document.getElementById('battery-voltage').textContent = data.battery.voltage?.toFixed(2) || '--';
            document.getElementById('battery-remaining').textContent = data.battery.remaining?.toFixed(1) || '--';
        }
    }

    updatePosition(data) {
        if (data.latitude && data.longitude) {
            const lat = data.latitude;
            const lon = data.longitude;
            
            // Update map marker
            this.marker.setLatLng([lat, lon]);
            this.map.setView([lat, lon], this.map.getZoom());
            
            // Update telemetry display
            document.getElementById('latitude').textContent = lat.toFixed(6);
            document.getElementById('longitude').textContent = lon.toFixed(6);
            if (data.depth !== undefined) {
                document.getElementById('depth').textContent = data.depth.toFixed(2);
            }
        }
    }

    updateBattery(data) {
        if (data.voltage !== undefined) {
            document.getElementById('battery-voltage').textContent = data.voltage.toFixed(2);
        }
        if (data.remaining !== undefined) {
            document.getElementById('battery-remaining').textContent = data.remaining.toFixed(1);
        }
    }

    updateSystemStatus(data) {
        // Update MAVLink status
        const mavlinkStatus = document.getElementById('mavlink-status');
        if (data.mavlink_connected) {
            mavlinkStatus.textContent = 'Connected';
            mavlinkStatus.className = 'badge bg-success';
        } else {
            mavlinkStatus.textContent = 'Disconnected';
            mavlinkStatus.className = 'badge bg-danger';
        }

        // Update video status
        const videoStatus = document.getElementById('video-status');
        if (data.video_streaming) {
            videoStatus.textContent = 'Streaming';
            videoStatus.className = 'badge bg-success';
        } else {
            videoStatus.textContent = 'Stopped';
            videoStatus.className = 'badge bg-danger';
        }

        // Update logging status
        const loggingStatus = document.getElementById('logging-status');
        if (data.data_logging) {
            loggingStatus.textContent = 'Active';
            loggingStatus.className = 'badge bg-success';
        } else {
            loggingStatus.textContent = 'Stopped';
            loggingStatus.className = 'badge bg-danger';
        }

        // Update flight mode
        if (data.flight_mode) {
            document.getElementById('flight-mode').textContent = data.flight_mode;
        }
    }

    async triggerSyringe(syringeNumber) {
        try {
            const response = await fetch(`/control/syringe${syringeNumber}/trigger`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ duration: 2.0 })
            });

            const data = await response.json();
            if (data.success) {
                this.showAlert(`Syringe ${syringeNumber} triggered successfully`, 'success');
                this.sampleCount++;
                this.updateSampleCount();
            } else {
                this.showAlert(`Failed to trigger syringe ${syringeNumber}: ${data.error}`, 'danger');
            }
        } catch (error) {
            this.showAlert(`Error triggering syringe ${syringeNumber}: ${error.message}`, 'danger');
        }
    }

    async controlArm(action) {
        try {
            const response = await fetch(`/control/arm/${action}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            const data = await response.json();
            if (data.success) {
                this.showAlert(`Robotic arm ${action} command sent`, 'success');
            } else {
                this.showAlert(`Failed to control arm: ${data.error}`, 'danger');
            }
        } catch (error) {
            this.showAlert(`Error controlling arm: ${error.message}`, 'danger');
        }
    }

    async controlLights(state) {
        try {
            const response = await fetch(`/control/lights/${state}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            const data = await response.json();
            if (data.success) {
                this.showAlert(`Lights turned ${state}`, 'success');
            } else {
                this.showAlert(`Failed to control lights: ${data.error}`, 'danger');
            }
        } catch (error) {
            this.showAlert(`Error controlling lights: ${error.message}`, 'danger');
        }
    }

    async emergencyStop() {
        if (confirm('Are you sure you want to activate emergency stop? This will stop all operations.')) {
            try {
                const response = await fetch('/control/emergency/stop', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    }
                });

                const data = await response.json();
                if (data.success) {
                    this.showAlert('Emergency stop activated!', 'danger');
                } else {
                    this.showAlert(`Emergency stop failed: ${data.error}`, 'danger');
                }
            } catch (error) {
                this.showAlert(`Emergency stop error: ${error.message}`, 'danger');
            }
        }
    }

    async exportData() {
        try {
            const response = await fetch('/api/export/samples');
            const data = await response.json();
            if (data.success) {
                this.showAlert(`Data exported to ${data.filename}`, 'success');
            } else {
                this.showAlert(`Export failed: ${data.error}`, 'danger');
            }
        } catch (error) {
            this.showAlert(`Export error: ${error.message}`, 'danger');
        }
    }

    async viewLogs() {
        try {
            const response = await fetch('/api/logs/samples?limit=50');
            const data = await response.json();
            if (data.success) {
                this.displayLogsModal(data.data);
            } else {
                this.showAlert(`Failed to load logs: ${data.error}`, 'danger');
            }
        } catch (error) {
            this.showAlert(`Error loading logs: ${error.message}`, 'danger');
        }
    }

    displayLogsModal(logs) {
        // Create modal HTML
        const modalHtml = `
            <div class="modal fade" id="logsModal" tabindex="-1">
                <div class="modal-dialog modal-lg">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title">Sample Collection Logs</h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                        </div>
                        <div class="modal-body">
                            <div class="table-responsive">
                                <table class="table table-striped">
                                    <thead>
                                        <tr>
                                            <th>Timestamp</th>
                                            <th>Sample ID</th>
                                            <th>Location</th>
                                            <th>Syringe</th>
                                            <th>Volume</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        ${logs.map(log => `
                                            <tr>
                                                <td>${new Date(log.timestamp).toLocaleString()}</td>
                                                <td>${log.sample_id || '--'}</td>
                                                <td>${log.latitude?.toFixed(4)}, ${log.longitude?.toFixed(4)}</td>
                                                <td>${log.syringe_number || '--'}</td>
                                                <td>${log.volume_collected || '--'} ml</td>
                                            </tr>
                                        `).join('')}
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;

        // Remove existing modal if any
        const existingModal = document.getElementById('logsModal');
        if (existingModal) {
            existingModal.remove();
        }

        // Add modal to page
        document.body.insertAdjacentHTML('beforeend', modalHtml);

        // Show modal
        const modal = new bootstrap.Modal(document.getElementById('logsModal'));
        modal.show();
    }

    updateSampleCount() {
        document.getElementById('sample-count').textContent = this.sampleCount;
    }

    updateTelemetryCount() {
        document.getElementById('telemetry-count').textContent = this.telemetryCount;
    }

    showAlert(message, type = 'info') {
        // Create alert element
        const alertHtml = `
            <div class="alert alert-${type} alert-dismissible fade show" role="alert">
                ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            </div>
        `;

        // Add to page
        const container = document.querySelector('.container-fluid');
        container.insertAdjacentHTML('afterbegin', alertHtml);

        // Auto-remove after 5 seconds
        setTimeout(() => {
            const alert = container.querySelector('.alert');
            if (alert) {
                alert.remove();
            }
        }, 5000);
    }
}

// Initialize dashboard when page loads
document.addEventListener('DOMContentLoaded', () => {
    window.roverDashboard = new RoverDashboard();
});

// Handle page visibility changes
document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible' && window.roverDashboard) {
        // Refresh data when page becomes visible
        window.roverDashboard.socket.emit('request_telemetry');
        window.roverDashboard.socket.emit('request_status');
    }
});

// Handle window resize
window.addEventListener('resize', () => {
    if (window.roverDashboard && window.roverDashboard.map) {
        setTimeout(() => {
            window.roverDashboard.map.invalidateSize();
        }, 100);
    }
});
