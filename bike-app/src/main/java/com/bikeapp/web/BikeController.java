package com.bikeapp.web;

import com.bikeapp.query.BikeSummary;
import com.bikeapp.query.BikeSummaryList;
import com.bikeapp.query.FindAllBikesQuery;
import com.bikeapp.query.FindBikeQuery;
import org.axonframework.queryhandling.QueryGateway;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;
import java.util.concurrent.CompletableFuture;

@RestController
@RequestMapping("/api/bikes")
public class BikeController {

    private final QueryGateway queryGateway;

    public BikeController(QueryGateway queryGateway) {
        this.queryGateway = queryGateway;
    }

    @GetMapping
    public CompletableFuture<List<BikeSummary>> getAllBikes() {
        return queryGateway.query(new FindAllBikesQuery(), BikeSummaryList.class)
                .thenApply(BikeSummaryList::bikes);
    }

    @GetMapping("/{bikeId}")
    public CompletableFuture<ResponseEntity<BikeSummary>> getBike(@PathVariable String bikeId) {
        return queryGateway.query(new FindBikeQuery(bikeId), BikeSummary.class)
                .thenApply(bike -> bike != null
                        ? ResponseEntity.ok(bike)
                        : ResponseEntity.notFound().build());
    }
}
