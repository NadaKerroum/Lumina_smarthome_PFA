<?php

namespace App\Tests\Integration\Controller;

use App\Entity\client\Client;
use App\Tests\AuthenticatedWebTestCase;
use Symfony\Component\PasswordHasher\Hasher\UserPasswordHasherInterface;

class ClientProfileControllerTest extends AuthenticatedWebTestCase
{
    public function testGetProfilNotFound(): void
    {
        $client = $this->createAuthenticatedClient();

        $client->request('GET', '/api/client/profil/999999');

        $this->assertResponseStatusCodeSame(404);
    }

    public function testUpdateProfil(): void
    {
        $clientEntity = new Client();
        $clientEntity->setEmail('client-update@example.com');
        $clientEntity->setNom('Ancien');
        $clientEntity->setPrenom('Nom');
        $clientEntity->setRole('CLIENT'); 
        $clientEntity->setTelephone('0600000000');
        $clientEntity->setCin('CIN' . random_int(100000, 999999)); 
       

        $hasher = self::getContainer()->get(UserPasswordHasherInterface::class);
        $clientEntity->setPassword($hasher->hashPassword($clientEntity, 'Password123!'));

        $this->entityManager->persist($clientEntity);
        $this->entityManager->flush();

        $httpClient = $this->createAuthenticatedClient();

        $httpClient->request(
            'PUT',
            '/api/client/profil/' . $clientEntity->getId(),
            [],
            [],
            ['CONTENT_TYPE' => 'application/json'],
            json_encode(['nom' => 'Nouveau', 'telephone' => '0600000000'])
        );

        $this->assertResponseIsSuccessful();
        $data = json_decode($httpClient->getResponse()->getContent(), true);
        $this->assertSame('Nouveau', $data['client']['nom']);
    }
}