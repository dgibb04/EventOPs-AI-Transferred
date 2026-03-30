# Venue Profile: University Lecture Hall (Standard)

## Document ID: VENUE-UNIV-001
## Version: 1.2
## Category: Venue Specification

### Venue Overview
Standard university lecture hall commonly used for technical workshops, hackathon training sessions, and bootcamps. This profile represents typical specifications found at North American universities.

### Physical Specifications
- **Capacity**: 50-80 seated attendees
- **Layout**: Tiered seating with fixed desks, forward-facing
- **Desk Space**: Approximately 24 inches per seat — sufficient for laptop only (no external monitor)
- **Accessibility**: ADA/AODA compliant with wheelchair-accessible seating in front rows
- **Climate Control**: Central HVAC, typically 68-72°F. Rooms with 50+ people and laptops can overheat — request HVAC adjustment for events.

### Power Infrastructure
- **Outlet Availability**: Power strips along every other row, approximately 1 outlet per 2-3 seats
- **Total Circuit Capacity**: ~30 amps across room circuits
- **Limitation**: Not every seat has direct outlet access. Attendees in middle seats may need extension cords.
- **Recommendation**: Bring 10-15 extension cords (6ft minimum) and power strips. Announce "bring a fully charged laptop" in pre-event communications.
- **Charging Constraint**: With 50+ laptops drawing power simultaneously, circuit breakers may trip. Stagger intensive computing tasks if possible.

### Network Infrastructure
- **Wi-Fi Standard**: 802.11ac (Wi-Fi 5)
- **Bandwidth**: 100Mbps shared across venue
- **Per-User Effective Bandwidth**: ~2-3Mbps with 40+ concurrent users
- **SSID**: Typically eduroam or a guest network
- **Firewall Restrictions**: University networks often block: SSH (port 22), custom ports above 8080, Docker Hub, some cloud APIs
- **Critical Limitation**: Simultaneous large downloads (e.g., 40 people installing Anaconda) WILL saturate the connection. Pre-installation or USB distribution is mandatory for packages >200MB.
- **Wired Ethernet**: Usually available at instructor podium only

### AV Equipment
- **Projector**: Ceiling-mounted, HDMI and VGA input
- **Resolution**: 1920x1080 (Full HD) — code will be readable if font size is 16pt+
- **Screen Size**: ~120 inches diagonal
- **Audio**: Built-in ceiling speakers with microphone at podium
- **Recommendation**: Use a dark IDE theme with high contrast. Increase terminal font to minimum 18pt for rear-row visibility.

### Time Constraints
- **Availability**: Typically bookable in 2-hour blocks, maximum 8 hours per day
- **Setup Access**: 30 minutes before event start for AV testing
- **Mandatory Breaks**: University policy often requires room vacated for 15 minutes every 2 hours for ventilation
- **Cleanup**: Room must be returned to original configuration within 15 minutes of event end

### Catering and Amenities
- **Food Policy**: Beverages allowed, food may be restricted to lobby area
- **Restrooms**: Available on same floor, 1-2 minute walk
- **Parking**: University parking may require pre-arranged permits for attendees

### Workshop Suitability Notes
- **Best For**: Lecture-heavy workshops, demos, workshops up to 50 attendees
- **Limitations**: Fixed seating limits group work. No outlet at every seat limits extended coding sessions. Shared Wi-Fi limits simultaneous downloads.
- **Recommendation**: For hands-on coding workshops, cap attendance at 40 despite 80-seat capacity to ensure adequate power and Wi-Fi bandwidth per attendee.
