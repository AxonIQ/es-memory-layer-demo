package com.bikeapp.event;

public record BikeCheckedOut(String bikeId, String renter, String sharingReference, String location) {
}
