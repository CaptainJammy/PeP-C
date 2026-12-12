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
