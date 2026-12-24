# Development Roadmap
## Version 0.1
### 1. Project Foundation

- [x] Set up repository
- [x] Set up python environments
- [x] Initial folder structure
- [x] Basic application entry points

### 2. Communication Prototype

- [x] Establish TCP connection between Pi and PC
- [x] Exchange simple JSON messages and display connection status

### 3. Initial Telemetry

- [x] Request CPU usage from Windows and return it as JSON
- [x] Display on the Pi

### 4. Connection Reliability

- [x] Implement connection monitoring
- [x] Create disconnect detection
- [x] Automatically reconnect

### 5. UI Development

Create five main screens:

- [x] Telemetry
- [x] Controls
- [ ] PC Status
- [ ] Settings
- [x] Home

### 6. Remote Controls

- [x] Media Controls
- [x] System power commands
- [x] Wake on Lan functionality
- [x] Basic mouse functionality
- [x] Basic keyboard functionality

## Later goals

### 7. Hardware

- [ ] Add Buttons
- [ ] Add Joysticks
- [ ] Add battery system

### 8. Testing/Finalization

- [ ] Test full system with peer review (both tech friends and normal friends)
- [ ] Optimize for network throughput, specifically to improve input responsiveness
- [ ] Add ability to connect nonlocally
- [ ] Resolve bugs
- [ ] Finalize startup behavior
- [ ] Polish UI