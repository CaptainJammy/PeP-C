# Dev Log!

## 11/28/26

- Created Project filesystem and finished writing the project specifications
- Created project goals in `development-roadmap.md`
- Created connection specifications in `communications.md`
- Established seperate startup processes for PC and Handheld
- Implemented JSON config loading and auto default generation
- Added checks for config structure, app name, and logging level
- Created terminal and file logging, with logs appended between launches
- Invalid JSON and invalid logging levels stop initialization and generate error logs
- Tested normal startup on both Windows and Pi
- Successful default config regeneration, invalid JSON handling, and invalid logging-level handling
- Verified startup and generation of config and log files on Pi

## 11/30/26

- Implemented a TCP server and client
- Successful ping/pong communication between the PC and the Pi
- Added newline-delimited message buffering and processing (including support for fragmented and consecutive messages)
- Enforced 64KB max message size with room for later configuration
 
### Today's Tests:
- Normal ping/pong communication
- Fragmented message
- Multiple message
- Incomplete message with disconnect
- Oversized message
- Verified that the server continues accepting connections after client disconnections

### Next Steps:
- Add background server execution via non-daemon thread
- Add controlled server shutdown and socket cleanup
- Integrate server into PC companion application

## 12/1/26

- Happy December!
- Integrated server into the PC companion's startup process via non-daemon background thread
- Implemented controlled shutdown using threading events and socket cleanup
- Added startup error reporting and exclusive port binding

### Today's Tests:
- A second PeP-C instance cannot bind to an occupied port
- Startup failures are reported to the main application

### Next Steps:
- Test shutdown while a client is connected
- Test client reconnection after disconnection
- Continue validating error handling and server reliablility

## 12/2/26

- Implemented and reviewed server-side message processing through `process_message()`
- Added message handler dispatching and response-type mapping
- Implemented a variety of standard error responses
- Set up pytest

### Today's tests:
#### 'process_message()'
- Unknown message types
- Invalid handler return values
- Missing response type mappings
- Unexpected handler exceptions
- Returning correct response types

### Next Steps:
- Test server-side message parsing and validation
- Continue validation JSON communication protocol
- Integrate JSON messaging with existing TCP server and client
- Test shutdown whilst a client is connected
- Test client reconnection post shutdown

## 12/11/26 and 12/12/26

### Handheld UI development
- Continued development of the Pygame handheld interface
- Established modular screen and component structure to keep rendering seperate from shared UI components
- Created the app registry to define launcher applications
- Implemented reusable app tiles
- Added centralized asset loading for PNG images and bundled fonts
- Implemented image caching to avoid repeatedly loading the same image files
- Added the Launcherstate component to manage launcher scrolling state
- Built the Home screen header with the PeP-C logo, application title, PC configuration text, and connection status indicator (to be updated later as well)
- Implemented the four initial launcher applications: Telemetry, Controls, PC Status, and Settings
- Added automatic grid positioning so additional apps can wrap into new rows
- Added a scrollbar (not currently visible due to not enough apps lol)
- Integrated viewport clipping so launcher content can't draw outside of its designated area

### Today's tests
- Verified that the app registry correctly supplies launcher app data
- Verified that app tiles load and display their corresponding icons
- Verified that bundled fonts load successfully
- Corrected asset path handling and image cache behavior
- Corrected scrollbar calculations
- Scrollbar is now hidden when scrolling isn't necessary

### Next Steps
- Implement mouse-wheel scrolling
- Implement draggable scrollbar interaction
- Implement touchscreen swipe scrolling on empty launcher space
- Distinguish app taps from swipe gestures
- Account for application labels in launcher content-height calculations
- Implement launcher application selection and navigation
- Continue development of individual application screens

## Secret 12/12/26 devlog :)
- Added mousewheel scrolling to Home screen
- Implemented scroll offset updates with boundaries
- Added scrollbar scrolling to Home screen
- Added swipe gesture handling
- Restricted swipe initiation to the launcher viewport
- Corrected content-height calculations to account for app labels

### Tonight's tests
- Mousewheel scrolling works in both directions
- Scrollbar dragging works from multiple grab positions
- Scroll boundaries and clamping work as intended
- Bottom app labels remain visible when scrolled as far down as possible
- Small pointer movements do not initiate scrolling
- Swipe gestures work as intended
- Scrollbar dragging takes priority over launcher swiping
- 6 temporary test apps are currently in the viewport to support later tests

### Next Steps
- App tile selection
- Distingish app taps from swipe gestures and route selections via app IDs
- Add navigation between Home and other (placeholder) screens
- Connect header to live PC information
- Test touchscreen behavior on Pi (can I use the scrollbar and swipe consistently?)
- Final Home screen testing before moving on to Telemetry

## 12/14/26

- Implemented all five telemetry cards for the telemetry screen
- Added placeholder values for metrics
- Implemented visual elements (i.e. CPU usage history panel)

### Testing

- Rendered the telemetry cards with intended design

### Next Steps

- Connect telemetry to the UI
- Finish the header in a way that can be shared across screens
- Implement visual aspects of telemetry page (bars, graphs)
- Implement network speed monitoring

## 12/15/2026

- Completed integration of live telemetry into the Pi interface
- CPU: Added live usage readings, temperature monitoring, and a rolling usage history graph
- Memory: Integrated RAM usage, used/total capacity, and a dynamic utilization bar
- GPU: Added GPU utilization, temperature, and VRAM usage monitoring
- Storage: Added dynamic storage information for both C: and D: drives, including used space, total capacity, and utilization bars
- Network: Added download and upload speed monitoring
- Created a reusable header to be shared between all screens
- Integrated telemetery updates into the handheld's network worker
- Added PC hostname information to the existing ping/pong exchange
- Added network speed calculations using Windows network statistics

### Today's Tests

- Header UI placement for the home button was fixed
- Fixed the coloring of the connected/disconnected header UI to be fully green and fully red rather than the text one color and the circle another
- Plenty of UI fine tuning during and after telemetry implementation, mostly just typo fixes
- Connection-loss detection and UI status updates tested and fixed to work as intended

### Next Steps
- Implement Home button navigation
- Begin implementation of the Controls screen
- Add launcher app-icon navigation

## 12/17/2026
- Added Controls screen to the screens registry
- Implemented Home screen button navigation
- Implemented launcher app-icon navigation
- Created the controls screen layout in Pygame
- Added four mode tabs: Media, Power, Mouse, and Keyboard
- Created a reusable content card
- Added the media information section
- Replaced playback button graphics to feel more authentic
- Implemented dynamic Play/Pause icon selection based on playback state
- Seperated controls rendering into seperate functions

### Next Steps
- Implement volume slider interaction
- Connect playback buttons to Windows media controls
- Retrieve active application and track information
- Implement Power, Mouse, and Keyboard modes
- Add interactive tab switching and persistent selected-mode state

## 12/19/2026

- Implented remote play/pause, previous track, next track, and mute controls using Windows media key events
- Added a Windows Global System Media Transport Controls monitor to detect playback state
- Implemented mute-state detection via Windows audio endpoint
- Created a network endpoint to transmit playback and mute status to the handheld
- Updated the UI to dynamically switch play/pause and mute/unmute icons based on the PC's actual state
- Added periodic state polling at 0.35s intervals (a personal preference based on testing), allowing changes made directly in Windows to appear on the handheld
- Implemented PC-side volume retreival and adjustment
- Added a draggable volume slider to the handheld
- Configured the handheld to retrieve the current volume upon connection and refresh it after adjustments
- Implemented background telemetry collection and caching
- Configured telemetry to refresh every 5 seconds, allowing network requests to retrive cached sata instead of waiting for synchronous hardware readings
- Added clean background worker shutdown
- Extended windows media-state monitor to retreive the active application, track title, and artist using Windows media session APIs
- Added friendly application names for Spotify, Google Chrome, Microsoft Edge, and Mozilla Firefox, with application id fallback
- Seperated metadata refreshes from playback-state polling (2s vs. 350ms)
- Implemented 60-character text truncation with an ellipsis to prevent long track information from overflowing the display

### Today's Tests
- Verified remote play/pause functionality
- Verified previous track and next track commands
- Verified remote mute functionality
- Verified volume retrieval when connecting to the PC
- Verified volume adjustments through the handheld slider
- Adjusted slider to no longer bounce between previous and new value on input
- Verified mute-state detection
- Verified background telemetry caching and confirmed telemetry requests return cached data
- Verified metadate retrieval from Spotify and Google Chrome
- Confirmed application name, track title, and artist display correctly

### Next Steps
- Begin implementation of power controls and likely mouse controls if time allows

## 12/20/2026
- Added Power tab to the controls screen
- Added optional MAC address configuration to the PC companion's config file
- Implemented MAC address validation during initialization
- Added PC offline/online status to Power screen
- Displayed Wake-on-LAN configuration status and the last successful PC connection information
- Implemented remote Sleep, Restart, and Shut Down commands
- Added confirmation prompts and temporary status messages to prevent accidental power actions
- Implemented Wake-on-LAN magic packet generation and transmission using UDP broadcast
- Added automated tests for magic packet formatting and transmission

### Today's Tests
- Verified MAC address validation and configuration handling
- Verified Wake-on-LAN packet generation and transmission
- Verified Power tab rendering and connection information
- Tested power control interactions and confirmation behavior

## 12/21/2026
- Reworked Restart and Shut Down handling to defer Windows power commands until the PC companion server has completed its shutdown process
- Added shutdown-action reporting from the server to the main application thread
- Implemented orderly server shutdown before executiong Windows Restart or Shut Down
- Added process-state checks and timeout handling during media monitor cleanup
- Configured Windows power commands witha five-second delay and without force-closing applications, allowing Windows to handle unsaved-work prompts normally
- Added `max_log_entries` to the PC companion config, with a default of 10000 entries
- Added a validation requireing the configured maximum to be a positive integer
- Created a custom `RetentionFileHandler` to enfore the configured log-entry limit
- Introduced a record-seperator format to distinguish individual log records, preserving multiline exception tracebacks as single entries
- Added migration for existing logs by archiving logs that use the previous format
- Implemented automatic pruning during initialization and after every 100 new log entries
- Applied retention equally across all logging levels
- Verified server acknowledges power commands and shuts down cleanly
- Confirmed that the media-state reader, monitor, and telemetry worker stop during shutdown
- Tested an actual Windows Restart and confirmed that the PC companion initializes and reconnects correctly after manual reboot
- Tested an actual Windows Shut Down and confirmed that the PC companion initializes and reconnects correctly after manual reboot
- Created a benchmark to measure logging throughput and average time per entry
- Identified repeated full-file reads and prunihng after every entry as a significant performance bottleneck
- Changed pruning frequency to once every 100 entries
- Repeated perfomance testing with an increased retention limit of 100,000 entries
- Processed 100,000 log entries in **25.992 seconds**, averaging **0.260ms per entry** (a **44x** performance boost from the repeated full file reads)
- Verified that the oldest and newest entries were retained in chronological order when the configured limit was 100,000

### Today's Tests
- Verified retention with a deliberately small limit of five entries
- Confirmed that startup pruning enforces the configured limit
- Verified that the newest entries are retained after pruning
- Successfully stress-tested retention with 100,000 entries
- Confirmed that the first and last benchmark entries remained present and correctly ordered
- Confirmed Wake-on-LAN works

### Next Steps
- Implement basic mouse controls
- Implement basic keyboard controls
- Start development on PC Status and Settings screens

## 12/23/26

- Implemented touchscreen inpuit handling using Python's evdev library
- Added automatic discovery and initialization of the WCH touchscreen device
- Implemented a dedicated background thread for reading touchscreen events
- Added multitouch tracking using Linux multitouch slots and tracking IDs
- Implemented touchscreen input with existing network worker
- Added single-finger pointer movement and left clicking
- Added two-finger vertical scrolling and right clicking
- Added mouse movement and scrolling event aggregation to reduce unnecessary network requests
- Restricted mouse functionality to the Mouse tab in the Controls screen inside the touchpad rectangle
- Configured Pygame interface to launch in fullscreen mode
- Created a reusable on-screen keyboard component
- Implemented keyboard layout and visual key states
- Integrated rendering into the controls screen
- Connected keyboard to the existing network worker
- Added keyboard press and release transmission
- Added PC-side keyboard event processing
- Implemented modifier key tracking and handling
- Added Caps Lock state retrieval when establishing a connection
- Integrated Caps Lock state sync into the UI

### Today's Tests
- Verified touchscreen device discovery and initialization on the Raspberry Pi
- Confirmed successful touchscreen event reading through evdev
- Verified single and double finger movement on the PC
- Verified tap detection (both single and double clicks)
- Confirmed that dragging moves pointer without clicking
- Confirmed holding a finger does not click
- Verified mouse functionality is disabled outside of the controls tab
- Verified touch gestures both beginning and moving outside the touchpad rectangle do not activate mouse controls
- Verified keyboard input transmission between the handheld and the PC companion
- Confirmed successful Caps Lock state retrieval upon connection
- Tested keyboard press and release handling
- Verified modifer key interactions

### Next Steps
- Begin development of the PC Status screen

## 12/25/2026

- Merry Christmas!
- Began development of the PC Status screen
- Added persistent connection information using a state manager
- Added storage of the last conected PC name and connection timestamp
- Added validation for persisted state values
- Added recovery from malformed or invalid state files
- Added timestamped backups of correupted state files before restoring defaults
- Added round-trip connection latency measurement of the ping request
- Added independent version information for the handheld and PC Companion

### Today's Tests

- Verified persistant connection information across restarts
- Tested loading valid saved state
- Tested recovery from malformed JSON and invalid field types
- Verified corrupted state backups preserve their original contents
- Verified latency measurements and their reset post-disconnect
- Verified PC and handheld version information displays correctly

## 12/26/2026

- Completed PC status screen layout
- Added Connection, System Information, and PeP-C Companion cards
- Displayed connection status, PC name, last successful connection, and latency
- Added OS, processor, graphics, and architechure information
- Added handheld and PC Companion version information
- Implemented scrolling and scrollbar interaction
- Completed the PC Status screen and its connection diagnostics

### Today's Tests

- Verified scrolling and scrollbar interaction
- Verified system information is displayed correctly
- Verified connection details and latency presentation
- Verified the screen handles disconnected states correctly

## 12/27/26

- Began development of the Settings screen
- Implemented a vertically scrollable settings layout
- Added Display, Network, and Application sections
- Created a reusable animated IOS-style switch component
- Created a dropdown component
- Added Wake on Touch and Screen Timeout controls
- Implemented dropdown selection and interaction handling
- Added scrolling and scrollbar dragging

### Today's Tests

- Verified settings screen rendering and scrolling
- Tested reusable Switch and Dropdown components
- Verified dropdown selection and open/close behavior

## 12/28/2026

- Implemented named PC connection profiles
- Added persistent storage of connection profiles and the active connection
- Added runtime connection switching into the network worker
- Added Auto-Reconnect configuration
- Implemented persistent settings storage with validation and default restoration
- Added automatic startup configuration through the user-level systemd service
- Implemented display inactivity timeout and wake-on-touch behavior
- Added configurable default home screen selection
- Added configurable telemetry refresh intervals
- Added configurable startup delay and Keep Screen Awake settings
- Implemented the Reset Settings action

### Today's Tests
- Added tests for settings creation, loading, validation, and saving
- Added tests for connection profile loading, validation, and switching
- Verified missing settings are populated with defaults
- Verified invalid settings values are replaced with defaults
- Tested connection switching and persistance
- Verified display timeout and wake behavior

## 12/29/2026

- Completed integration of the Settings screen with the handheld application
- Integrated settings persistance with application startup and runtime behavior
- Improved automatic startup handling for different OSs
- Added warnings when automatic startup management is attempted outside of linux
- Added application exit handling through the Settings screen
- Corrected the default settings and startup configuration

### Today's Tests

- Verified settings reset restores the configured defaults
- Tested automatic startup behavior on the Raspberry Pi
- Verified the application exit action
- Tested connection management and settings persistance
- Verified configured startup and telemetry preferences are applied

## 12/30/2026

- Completed the remainging software prototype adjustments
- Reconfigured the UI to launch in fullscreen mode (after temporary testing removal a while ago)
- Updated default settings yet again
- Removed temporary placeholder test applications from forever ago
- Corrected automatic startup warning behavior
- Successfully established a working battery-powered prototype configuration with touchscreen functionality!!

