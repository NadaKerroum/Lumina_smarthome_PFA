package com.example.pfa__springBoot.Repository;

import com.example.pfa__springBoot.Entity.Abonnement;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;
import java.util.List;
import java.util.Optional;

@Repository 
public interface AbonnementRepository extends JpaRepository<Abonnement, Long> {

    List<Abonnement> findByUserId(Long userId);

    Optional<Abonnement> findByStripeSubscriptionId(String subscriptionId);

   
    Optional<Abonnement> findTopByUserIdOrderByDateDebutDesc(Long userId);

    
    @Query("SELECT DISTINCT a.userId FROM Abonnement a")
    List<Long> findDistinctUserIds();   



 
    default Abonnement findActiveByUserId(Long userId) {
        return findByUserId(userId).stream()
                .max((a1, a2) -> a1.getDateFin().compareTo(a2.getDateFin()))
                .orElse(null);
    }}