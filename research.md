# SocketSpot — Smart Café Seating and Charging Optimiser

## Problem Statement

1. Remote workers often visit cafés to work on their laptops.
2. While visiting Third Wave Coffee, I noticed that charging-enabled seats were considerably more occupied than regular seats.
3. Out of 20 observed seats, 9 were vacant, but only 2 vacant seats had access to an unused charging socket.
4. Customers may have to settle for seats without charging access and interrupt their work later to relocate.
5. SocketSpot aims to recommend suitable seating based on occupancy, charging access and socket availability.

## Who am I building this for?

- **Name:** Divyankush
- **Occupation:** Data Analyst
- **Location:** Third Wave Coffee
- **Observation date:** 17 December 2026

Divyankush works remotely from cafés on some weekdays and prefers seats with accessible charging points. During busy periods, he sometimes occupies a seat without charging access and relocates when a suitable seat becomes available.

## Proposed Solution

Build a lightweight Python application that analyses observed seating and charging availability and recommends suitable seats for laptop users based on their charging requirements.

## Existing Solutions and Their Limitations

### 1. LaptopFriendly

LaptopFriendly helps remote workers discover cafés and other work-friendly locations based on amenities such as Wi-Fi, power sockets and seating facilities.

**Limitation:** Knowing that a café has charging sockets does not guarantee that a suitable seat is available when a customer arrives.

For Divyankush, the challenge is finding a vacant seat with an accessible, unused charging socket within the café itself.

### 2. Google Maps — Popular Times

Google Maps provides information about how busy a location typically is at different times of the day and, where available, its current busyness.

**Limitation:** Overall occupancy does not necessarily reflect charging availability.

During my observation, the café was only 55% occupied, while 83.33% of charging-enabled seats were occupied. A customer could therefore visit a relatively empty café and still struggle to find a suitable seat for working.

## Research Sources

### Source 1 — LaptopFriendly Mumbai

[Visit LaptopFriendly Mumbai](https://laptopfriendly.co/mumbai)

- Helps users discover work-friendly cafés and shared workspaces.
- Provides information about amenities such as Wi-Fi and power sockets.
- The listings do not provide individual seat-level charging availability.

### Source 2 — Google Popular Times

[Read Google's documentation on Popular Times](https://support.google.com/business/answer/6263531?hl=en)

- Uses aggregated and anonymised location data to estimate busyness.
- Provides historical trends and live visit information where available.
- Venue-level busyness cannot determine the availability of individual seats or charging sockets.

## Identified Gap

Both existing solutions help customers decide where or when to visit. However, neither directly addresses the problem of selecting a suitable seat once a customer is inside the café.

SocketSpot addresses this gap by using manually collected seat-level observations to recommend vacant seats with available charging access.

The recommendations represent the latest recorded observations and do not guarantee real-time availability.