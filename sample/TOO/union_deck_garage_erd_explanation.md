# Union Deck Garage ERD Explanation

## Overview
The Union Deck Garage is a mixed-use facility serving residents, visitors, and validated customers of the joint building/apartments/garage complex. The system uses License Plate Recognition (LPR) to track vehicles and manage parking spots.

## Entities and Their Attributes

### Resident
Represents users who live in the apartments and have special parking privileges.

**Description:**
- Residents can park in the garage without payment
- They can park anywhere in the garage at any time without restrictions
- They are issued permits by Honk
- Only one vehicle per permit can be parked at a time
- Additional vehicles from the same permit are treated as paid customers

**Attributes:**
- `resident_id` (Primary Key): Unique identifier for each resident
- `permit_id` (Foreign Key): Reference to the resident's permit
- `is_active`: Boolean indicating if the resident is currently active

### TransientUser
Represents visitors who pay for parking on a per-use basis.

**Description:**
- Can pay using various methods (Flowbird kiosk, MPP, MSM)
- Get 3 hours of free parking
- Must start payment within 15-20 minutes of parking
- Can park in flex spots and paid parking stalls
- Can extend their parking time through various payment methods

**Attributes:**
- `transient_id` (Primary Key): Unique identifier for each transient user
- `payment_method`: Method of payment used by the transient user
- `entry_time`: When the user entered the garage
- `exit_time`: When the user exited the garage
- `has_free_hours_used`: Boolean indicating if the user has used their free 3-hour period
- `free_hours_start`: When the free hours period started

### OperationsStaff
Represents staff members who need special access to the garage.

**Description:**
- Can use the garage without triggering violations
- Have management capabilities over parking spots
- Their vehicles are exempt from normal parking rules

**Attributes:**
- `staff_id` (Primary Key): Unique identifier for each staff member
- `role`: Staff member's role
- `is_active`: Boolean indicating if the staff member is currently active
- `access_start`: When the staff member's access begins
- `access_end`: When the staff member's access ends

### ReservationHolder
Represents transient users who have pre-paid for their parking session.

**Description:**
- Have pre-paid parking sessions
- Get 3 hours of free parking (same as transient users)
- Treated as transient users if they arrive before reservation time
- Can park in flex spots and paid parking stalls during allowed times

**Attributes:**
- `reservation_id` (Primary Key): Unique identifier for each reservation
- `reservation_start`: Start time of the reservation
- `reservation_end`: End time of the reservation
- `payment_status`: Status of the payment for the reservation
- `has_free_hours_used`: Boolean indicating if the user has used their free 3-hour period
- `free_hours_start`: When the free hours period started

### Permit
Represents the parking permit issued to residents.

**Description:**
- Issued per resident by Honk
- Allows parking without payment
- Can be associated with multiple vehicles
- Only one vehicle per permit can be parked at a time

**Attributes:**
- `permit_id` (Primary Key): Unique identifier for each permit
- `resident_id` (Foreign Key): Reference to the resident who owns the permit
- `issue_date`: When the permit was issued
- `expiry_date`: When the permit expires
- `has_active_vehicle`: Boolean indicating if a vehicle from this permit is currently parked

### Vehicle
Represents vehicles that can park in the garage.

**Description:**
- Can be owned by residents, transient users, or operations staff
- Can have a permit (if owned by a resident)
- Can be in a paid session
- Can receive violations
- Operations vehicles are exempt from violations

**Attributes:**
- `license_plate` (Primary Key): Vehicle's license plate number
- `permit_id` (Foreign Key): Reference to the permit covering this vehicle
- `vehicle_type`: Type of vehicle
- `is_operations_vehicle`: Boolean indicating if this is an operations vehicle
- `resident_id` (Foreign Key): Reference to resident owner (if applicable)
- `transient_id` (Foreign Key): Reference to transient user owner (if applicable)
- `staff_id` (Foreign Key): Reference to staff owner (if applicable)
- `is_paid_session`: Boolean indicating if the vehicle is currently in a paid session

### ParkingSpot
Base entity for all parking spots in the garage.

**Description:**
- Can be one of three types: ResidentOnlySpot, PaidParkingSpot, or FlexSpot
- Tracks occupancy status
- Managed by operations staff

**Attributes:**
- `spot_id` (Primary Key): Unique identifier for each parking spot
- `is_occupied`: Boolean indicating if the spot is currently occupied
- `occupancy_start`: When the current occupancy began

### ResidentOnlySpot
Special parking spots reserved for residents.

**Description:**
- Only resident permanent holders can park here
- Available 24/7/365
- Part of the base ParkingSpot entity

**Attributes:**
- `resident_spot_id` (Primary Key): Unique identifier for each resident-only spot
- `spot_id` (Foreign Key): Reference to the base parking spot
- `is_24_7`: Boolean indicating if the spot is available 24/7

### PaidParkingSpot
Parking spots available for paid parking.

**Description:**
- Available for paid parkers 24/7/365
- Can also be used by residents
- Part of the base ParkingSpot entity

**Attributes:**
- `paid_spot_id` (Primary Key): Unique identifier for each paid parking spot
- `spot_id` (Foreign Key): Reference to the base parking spot
- `is_24_7`: Boolean indicating if the spot is available 24/7

### FlexSpot
Dynamic parking spots with time-based rules.

**Description:**
- Residents can park anytime
- Paid parkers can only park during certain times
- Number of spots can change based on demand
- Part of the base ParkingSpot entity

**Attributes:**
- `flex_spot_id` (Primary Key): Unique identifier for each flex spot
- `spot_id` (Foreign Key): Reference to the base parking spot
- `resident_allowed_start`: Start time when residents are allowed
- `resident_allowed_end`: End time when residents are allowed
- `transient_allowed_start`: Start time when transient users are allowed
- `transient_allowed_end`: End time when transient users are allowed
- `is_active`: Boolean indicating if the flex spot is currently active

### PaymentSession
Represents a parking payment transaction.

**Description:**
- Can be for paid parking or free hours
- Has a grace period for starting payment
- Can be extended through various payment methods
- Tracks payment status and amount

**Attributes:**
- `session_id` (Primary Key): Unique identifier for each payment session
- `transient_id` (Foreign Key): Reference to the transient user
- `start_time`: When the payment session started
- `end_time`: When the payment session ended
- `amount`: Amount paid
- `payment_method`: Method of payment used
- `is_free_hours`: Boolean indicating if this is using the free 3-hour period
- `grace_period_end`: When the 15-20 minute grace period ends

### Violation
Represents parking violations.

**Description:**
- Can be issued for various reasons (non-payment, unauthorized parking, time exceeded)
- Can be marked inactive if payment is made after violation
- Operations staff vehicles are exempt
- Can be issued for multiple vehicles from same permit

**Attributes:**
- `violation_id` (Primary Key): Unique identifier for each violation
- `license_plate` (Foreign Key): Reference to the vehicle's license plate
- `violation_type`: Type of violation
- `violation_time`: When the violation occurred
- `status`: Current status of the violation
- `is_active`: Boolean indicating if the violation is still active

## Key Relationships

1. **Vehicle Ownership**
   - A Resident can own multiple vehicles
   - A TransientUser can own multiple vehicles
   - An OperationsStaff can own multiple vehicles
   - Each vehicle can only be owned by one type of user

2. **Permit System**
   - A Resident can have multiple permits
   - Each Permit covers exactly one vehicle
   - A Vehicle can have at most one permit
   - Only one vehicle per permit can be parked at a time

3. **Parking Spot Types**
   - Each ParkingSpot must be exactly one of: ResidentOnlySpot, PaidParkingSpot, or FlexSpot
   - Residents can park in ResidentOnlySpots and PaidParkingSpots
   - TransientUsers and ReservationHolders can park in PaidParkingSpots
   - All user types can park in FlexSpots with time restrictions

4. **Payment and Violations**
   - TransientUsers and ReservationHolders can have multiple PaymentSessions
   - Vehicles can receive multiple Violations
   - OperationsStaff vehicles are exempt from violations
   - Payment sessions have a 15-20 minute grace period
   - Transient and Reservation users get 3 hours free parking per day

5. **Parking Management**
   - OperationsStaff can manage ParkingSpots
   - Vehicles can occupy ParkingSpots
   - Each ParkingSpot can be occupied by one vehicle at a time

## Business Rules

1. **Resident Parking**
   - Residents can park in ResidentOnlySpots 24/7
   - Residents can also park in PaidParkingSpots
   - Only one vehicle per permit is allowed to park at a time
   - Additional vehicles from the same permit are treated as paid customers

2. **Paid Parking**
   - PaidParkingSpots are available 24/7
   - TransientUsers and ReservationHolders can park in PaidParkingSpots
   - Payment sessions are required for paid parking
   - Users have 15-20 minutes grace period to start payment
   - First 3 hours are free for transient and reservation users

3. **Flex Spots**
   - Have specific time windows for different user types
   - Residents can park anytime
   - TransientUsers and ReservationHolders can only park during allowed times
   - Number of flex spots can change based on demand

4. **Operations Staff**
   - Have special access to the garage
   - Their vehicles are exempt from violations
   - Can manage parking spots

5. **Violations**
   - Can be issued for non-payment
   - Can be issued for parking in unauthorized spots
   - Can be issued for exceeding time limits
   - Can be marked inactive if payment is made after violation
   - Can be issued for multiple vehicles from same permit

6. **Payment Methods**
   - Cash payments via Flowbird kiosk
   - Credit card payments via MPP (Mobile Payment Platform)
   - Credit card payments via MSM (Multi Space Meters)
   - QR code payments via Honk app

## Integration Points

1. **Honk Integration**
   - Handles transient payments
   - Manages reservations
   - Issues resident permits
   - Provides QR codes for payment
   - Real-time spot availability updates

2. **Flowbird Integration**
   - Handles cash payments
   - Provides pay-by-plate functionality

3. **EcoParking Integration**
   - Provides LPR cameras
   - Manages spot occupancy
   - Provides customer-facing occupancy information

4. **Passport Integration**
   - Provides handheld enforcement capabilities
   - Manages violation issuance 