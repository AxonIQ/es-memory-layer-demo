package com.bikeapp.mcp;

import com.bikeapp.query.BikeSummary;
import com.bikeapp.query.BikeSummaryList;
import com.bikeapp.query.FindAllBikesQuery;
import com.bikeapp.query.FindBikeQuery;
import org.axonframework.queryhandling.QueryGateway;
import org.springframework.ai.mcp.annotation.McpTool;
import org.springframework.ai.mcp.annotation.McpToolParam;
import org.springframework.stereotype.Component;

import java.util.List;

@Component
public class BikeTools {

    private final QueryGateway queryGateway;

    public BikeTools(QueryGateway queryGateway) {
        this.queryGateway = queryGateway;
    }

    @McpTool(description = "List all bikes with their current rental status (AVAILABLE or RENTED)")
    public List<BikeSummary> getAllBikes() {
        return queryGateway.query(new FindAllBikesQuery(), BikeSummaryList.class)
                .join()
                .bikes();
    }

    @McpTool(description = "Get a specific bike by its ID, including its type, location, rental status and current renter")
    public BikeSummary getBike(@McpToolParam(description = "The bike ID, e.g. bike-abc123") String bikeId) {
        return queryGateway.query(new FindBikeQuery(bikeId), BikeSummary.class).join();
    }
}
