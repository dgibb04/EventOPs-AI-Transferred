# Venue Profile: Corporate Training Room

## Document ID: VENUE-CORP-001
## Version: 1.1
## Category: Venue Specification

### Venue Overview
Standard corporate training room found in office buildings. Typically used for internal bootcamps, upskilling sessions, and vendor-led technical training.

### Physical Specifications
- **Capacity**: 20-30 seated attendees
- **Layout**: Configurable tables (classroom, U-shape, or pod clusters)
- **Desk Space**: ~36 inches per seat — room for laptop plus notebook
- **Accessibility**: ADA/AODA compliant, elevator access, adjustable-height desks at 2-3 stations
- **Climate Control**: Dedicated HVAC zone, adjustable via thermostat in room

### Power Infrastructure
- **Outlet Availability**: Floor boxes every 6 feet, plus wall outlets. Approximately 1 outlet per seat.
- **Total Circuit Capacity**: ~60 amps (dedicated circuits for training rooms)
- **Status**: Every attendee should have direct access to power. Minimal extension cords needed.
- **Charging Constraint**: Minimal — corporate training rooms are designed for sustained laptop use.

### Network Infrastructure
- **Wi-Fi Standard**: 802.11ax (Wi-Fi 6) with dedicated access point in room
- **Bandwidth**: 500Mbps-1Gbps shared across floor, with QoS prioritization for training rooms
- **Per-User Effective Bandwidth**: ~15-25Mbps with 25 concurrent users
- **SSID**: Corporate network (may require pre-provisioned guest accounts)
- **Firewall Restrictions**: Corporate firewalls are typically MORE restrictive than university networks. Common blocks: GitHub SSH, Docker Hub, npm registry, PyPI, external APIs. **Pre-check with IT department 2 weeks before event.**
- **Wired Ethernet**: Available at most seats via floor boxes — recommended for bandwidth-intensive workshops
- **VPN Requirement**: Some corporate networks require VPN for external access. Verify this does not conflict with workshop tools.

### AV Equipment
- **Display**: 75-85 inch flat panel display or short-throw projector
- **Resolution**: 4K (3840x2160) — excellent code readability
- **Input**: HDMI, USB-C, wireless casting (Barco ClickShare or similar)
- **Audio**: Ceiling speakers with table-mounted microphones
- **Video Conferencing**: Room may have Teams/Zoom integration for hybrid workshops
- **Recommendation**: Test wireless casting before event — corporate AV systems often require specific adapters or software

### Time Constraints
- **Availability**: Bookable through corporate room reservation system, typically 8am-6pm
- **Setup Access**: Usually 15-30 minutes before booked time
- **Mandatory Breaks**: Company wellness policy may require 10-minute break every 60-90 minutes
- **Overtime**: After-hours use may require security arrangements and manager approval

### Catering and Amenities
- **Food Policy**: Catering typically arranged through corporate services, ordered 3-5 days in advance
- **Kitchen**: Break room with coffee and water usually adjacent
- **Restrooms**: Same floor, within 30 seconds walk
- **Parking**: Employee/visitor parking available, may need pre-registration

### Workshop Suitability Notes
- **Best For**: Hands-on coding workshops, small group collaboration, corporate training sessions
- **Advantages**: Excellent power and network, configurable layout, dedicated AV
- **Limitations**: Smaller capacity, corporate IT restrictions may block development tools, booking conflicts with other teams
- **Critical Action**: Submit IT firewall exception requests at least 2 weeks in advance for all external services the workshop requires (GitHub, Docker Hub, npm, pip, cloud APIs)
