<?php

namespace App\Tests;

use App\Entity\admin\Administrateur;
use App\Entity\client\Client;
use App\Entity\user\Utilisateur;
use Doctrine\ORM\EntityManagerInterface;
use Lexik\Bundle\JWTAuthenticationBundle\Services\JWTTokenManagerInterface;
use Symfony\Bundle\FrameworkBundle\KernelBrowser;
use Symfony\Bundle\FrameworkBundle\Test\WebTestCase;
use Symfony\Component\PasswordHasher\Hasher\UserPasswordHasherInterface;

abstract class AuthenticatedWebTestCase extends WebTestCase
{
    protected KernelBrowser $client;
    protected EntityManagerInterface $entityManager;

    protected function setUp(): void
    {
        $this->client = static::createClient();
        $this->entityManager = self::getContainer()->get(EntityManagerInterface::class);
    }

   
    protected function createAuthenticatedClient(?Utilisateur $user = null, string $role = 'CLIENT'): KernelBrowser
    {
        $user ??= $this->createTestUser($role);

        $tokenManager = self::getContainer()->get(JWTTokenManagerInterface::class);
        $token = $tokenManager->create($user);

        $this->client->setServerParameter('HTTP_Authorization', 'Bearer ' . $token);

        return $this->client;
    }

    
    protected function createTestUser(string $role = 'CLIENT', ?string $email = null): Utilisateur
    {
        $hasher = self::getContainer()->get(UserPasswordHasherInterface::class);
        $email ??= 'test+' . uniqid() . '@example.com';

        if ($role === 'ADMIN') {
            $user = new Administrateur();
        } else {
            $user = new Client();
            $user->setTelephone('0600000000');
            $user->setCin('CIN' . random_int(100000, 999999));
        }

        $user->setEmail($email);
        $user->setNom('Test');
        $user->setPrenom('User');
        $user->setRole($role); 

        $user->setPassword($hasher->hashPassword($user, 'Password123!'));

        $this->entityManager->persist($user);
        $this->entityManager->flush();

        return $user;
    }

    protected function createAdminClient(): KernelBrowser
    {
        return $this->createAuthenticatedClient(role: 'ADMIN');
    }
}