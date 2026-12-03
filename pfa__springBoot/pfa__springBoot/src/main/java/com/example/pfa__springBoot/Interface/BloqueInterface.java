package com.example.pfa__springBoot.Interface;

public interface BloqueInterface {

    void verifierTousLesAbonnements();


    boolean isBlockedForIA(Long userId);

    void notifierSemaineDeGrace();
}