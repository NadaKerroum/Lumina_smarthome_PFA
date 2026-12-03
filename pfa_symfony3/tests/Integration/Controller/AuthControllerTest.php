<?php

namespace App\Tests\Integration\Controller;

use App\Tests\AuthenticatedWebTestCase;

class AuthControllerTest extends AuthenticatedWebTestCase
{
    public function testLoginWithValidCredentials(): void
    {
        $email = 'login-test@example.com';
        $this->createTestUser('ROLE_CLIENT', $email);

        $this->client->request(
            'POST',
            '/api/login',
            [],
            [],
            ['CONTENT_TYPE' => 'application/json'],
            json_encode(['email' => $email, 'password' => 'Password123!'])
        );

        $this->assertResponseIsSuccessful();

        $data = json_decode($this->client->getResponse()->getContent(), true);
        $this->assertTrue($data['authenticated']);
        $this->assertNotEmpty($data['token']);
        $this->assertSame($email, $data['email']);
    }

    public function testLoginWithInvalidPassword(): void
    {
        $email = 'login-fail@example.com';
        $this->createTestUser('ROLE_CLIENT', $email);

        $this->client->request(
            'POST',
            '/api/login',
            [],
            [],
            ['CONTENT_TYPE' => 'application/json'],
            json_encode(['email' => $email, 'password' => 'MauvaisMotDePasse'])
        );

        $this->assertResponseStatusCodeSame(401);
    }

    public function testGetUserByIdRequiresValidId(): void
    {
        $client = $this->createAuthenticatedClient();

        $client->request('GET', '/api/users/999999');

        $this->assertResponseStatusCodeSame(404);
    }
}