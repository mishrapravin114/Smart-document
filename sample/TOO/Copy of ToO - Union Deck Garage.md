**Union Deck Theory of Operation \- May 8th, 2025**

Union Deck Garage is a mixed use garage that will service residents, visitors and validated customers going to the shops in the joint building/apartements/garage. This will be LPR to Spot functionality. 

## Garage/Lot Stall Rules

* Resident Only Stalls \- Only resident permanent holders can park here 24x7x365  
* Paid Parking Stalls \- Paid parkers can park here 24x7x365. Can residents park here too?  
* Flex Spots \- Residents can park here ANYTIME, paid parkers (transient and reservation) can only park here during certain times  
  * The number of assigned flex spots may change over time as demand changes  
* Spots indicated for each use case are set in ECO, and the use case needs to flow to SG Admin (Feature Enhancement, for now can be managed in each)

## Users

### Residents

* Users who live in the apartments.   
* They can park in the garage without having to pay.   
* They are allowed to park anywhere in the garage at any time without any restriction.   
* Residents can only park one vehicle in the parking lot at a given time  
* If additional vehicles part of the permit enters the garage while one is already parked, all subsequent vehicles should be treated as paid customers

### Transient Users

* These are users who can pay to park in the garage.   
* Transient users can pay for parking using cash (via Flowbird kiosk) or credit card with MPP's and MSM (Multi Space Meters- kiosks like flowbird)'s   
* Users are expected to start a payment session as soon as they are parked within a defined grace period (15-20 minutes)  
* Transient users are not charged for the first three hours that they park in the garage.   
* These parkers can park in flex spots (and paid parking stalls if that's needed)

### Reservation Holders

* These are transient users who have pre-paid for their parking session using a reservation platform/solution before coming to the garage.   
* \[Needs Clarification\] Three hours free is applied to reservation holders as well  
  


### Operations Staff

* Operations staff need to be able to use the garage without triggering any violations. 

## Usecases

1. Residents are issued Permits that allow them to park in the garage as a resident and not get cited. These permits are issued per resident by Honk.  
2. Residents can associate multiple vehicles to the issued permit. Only one vehicle is allowed to park in the parking lot at a time. If more than one vehicle is parked (without the second vehicle being associated with a paid session) a non-payment violation should be raised for the second vehicle.  
3. Transient users who do not pay within the defined grace period (15-20 min), then users will be flagged for a non-payment violation.  
4. Transients who start a payment transaction, can choose to add more time or only use the free 3 hours free and will be allowed to park in payment/flex spots.  
5. Transient users on a paid session through a MPP, will be able to add additional time when their time is near expiration through MPP notification. SG Admin should check for additional payment at the end of the original payment period. Additional time will be added if the user has paid for additional time. If additional time is not added, then a payment overstay violation is raised. If time is added after the overstay violation is created, the overstay violation should be marked as inactive. (DOES HONK ALLOW TO ADD TIME AFTER TIME HAS EXPIRED) we check the user has paid for additional time, and not that another 3 free hours has been activated. Honk needs to be configured to only allow 3 hours free per day, per license plate.  
6. Transient users on a paid session through a MSM, will be able to add additional time when their time is near expiration through the MSM. SG Admin should check for additional payment at the end of the original payment period. Additional time will be added if the user has paid for additional time. If additional time is not added, then a payment overstay violation is raised. If time is added after the overstay violation is created, the overstay violation should be marked as inactive. (DOES FLOWBIRD ALLOW TO ADD TIME AFTER TIME HAS EXPIRED) we check the user has paid for additional time, and not that another 3 free hours has been activated. Flowbird needs to be configured to only allow 3 hours free per day, per license plate.  
7. Reservation users who enter the garage during the reservation time-period, a payment transaction is created. Users can choose to add more time or only use the free 3 hours free and will be allowed to park in payment/flex spots. DOES HONK ALLOW ADDITIONAL TIME ON RESERVATIONS?  
8. Reservation users who enter the garage before the reservation time-period, will be treated as a transient user.

**Honk**  
The selected transient payment, reservations and permitting app will be Honk. Honk will place QR codes around the facility to start the transaction when you arrive at the garage. Transient customers will register/scan upon arrival within 15 minutes of getting to the garage. 

The Honk app will give these parkers 3 hours for free, then they will need validations to stay past 3 hours \- or pay. 

For reservations and permits, SG will query the Honk DB to check for compliance. Dev request: We tell Honk how many spots are available real time so there is not an opportunity to "oversell" the garage. 

Based on certain times of days, there would be more transient spaces than permitted apartment spaces. Just like the function needed at Wells Fargo, if a transient is in certain dual use spots, they need to vacate it prior to 5 pm as that spot becomes a permitted spot. Our system will need the capability of switching and alerting for cars not moved after 5pm. 

**Flowbird**  
For transient customers that wish to pay with cash, they will be able to do a pay by plate transaction at the Flowbird meter in the garage. 

**EcoParking**  
EcoParking will provide Axis 1465LE cameras as the LPR capture cameras and then have overhead cameras covering all spaces. We will be able to interface (RTSP) to both cameras. Eco will provide occupancy and customer facing occupancy. 

**Passport**  
Passport Parking will provide the handheld enforcement. We will need an interface here. 

**Denison Parking**  
Denison is the operator selected to run the garage. 

**Product Inputs: (Timelines tentative; Subjected to change basis other competing priorities + detailed designs + discussions with partners)**

**Phase 0.5 (End of June)**

* Honk integration for payment, reservation, monthly payment permit checks   
* Resident Permits will need to be manually uploaded (this is needed for us to check resident only parking related violations)  
* Residents permits to be queried from HONK as a valid payment plate.   
* No Flex Stall support  
* No support for Special Conditions Violations: Single resident user, multiple vehicle permit use case

**Phase1: (Target End July'25)**

* Flex Time window based spot permits (Northstar dependency)  
* No support for Special Conditions Violations: Single resident user, multiple vehicle permit use case

**Phase1.5: (Target Aug'25)**

* Passport enforcement


**Phase 2: (Target Sep/Oct'25))**

* Residents permits to be auto checked (No manual bulk upload required)   
* Support for Special Conditions Violations: Single resident user, multiple vehicle permit use case

Epic: [https://dev.azure.com/Smart Document/Smart Document/\_workitems/edit/9944](https://dev.azure.com/Smart Document/Smart Document/_workitems/edit/9944)

9735  
[Integration: Honk (Union Garage: Phase 0.5)](https://dev.azure.com/Smart Document/Smart Document/_workitems/edit/9735)  
9946  
[Time Window Support for Stall Based Permit Enforcement (Union Garage: Phase 1\)](https://dev.azure.com/Smart Document/Smart Document/_workitems/edit/9946)  
9945  
[Integration: Passport Enforcement (Union Garage: Phase 1.5)](https://dev.azure.com/Smart Document/Smart Document/_workitems/edit/9945)  
9947  
[Auto Check Resident Permit Grants from Honk (Permit Provider) (Union Garage: Phase 2\)](https://dev.azure.com/Smart Document/Smart Document/_workitems/edit/9947)  
9948  
[Resident Multiple Vehicles (Only one allowed) payment/stall permit check (Union Garage - Phase2)](https://dev.azure.com/Smart Document/Smart Document/_workitems/edit/9948)

**Open: (Target: TBD) \- Handling of ECO Parking**

**Option 1:**  

* Take all LPR and spot streams. Occupancy and spot to LPR is done by smart-document  
* Positives  
  * No change to the product  
* Negatives  
  * Significant capital escalation and deployment complexity   
  * Spot to LPR will take time to fine tune and will be at most 80% accurate  
  * Significant waste/duplication of capital resources between the SG/ECO deployments 

**Option 2: ([https://dev.azure.com/Smart Document/Smart Document/\_workitems/edit/9960](https://dev.azure.com/Smart Document/Smart Document/_workitems/edit/9960) \- Put on Hold and subjected to prioritization discussion based on option 1 deployments)**

* Assuming ECO parking has webhooks to provide LPR, spot occupancy, and Spot Image, Integrate directly with ECO parking for spot occupancy  
* Positives  
  * No hardware deployment. Purely cloud solution  
  * Likely higher and more accurate spot to LPR ratio   
* Negatives  
  * High dependency on what ECO provides. May be a significant effort as the full product has to be analyzed for functionality  gaps. While Spot occupancy may work. Many sub features may not function.   
  * Strategically it may not make sense to displace our occupancy solution with a partner occupancy solution. Pushes the system to be a pure integrator role. 

