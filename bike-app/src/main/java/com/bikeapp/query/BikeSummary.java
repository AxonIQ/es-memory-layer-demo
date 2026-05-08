package com.bikeapp.query;

public record BikeSummary(String bikeId, String bikeType, String location, BikeStatus status, String renter) {
}
