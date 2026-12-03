<?php

namespace App\Tests\Integration\Controller;

use App\Tests\AuthenticatedWebTestCase;

class AdminDashboardControllerTest extends AuthenticatedWebTestCase
{
    public function testDashboardRejectsAnonymousUser(): void
    {
        $this->client->request('GET', '/api/dashboard');

        $this->assertResponseStatusCodeSame(401);
    }

    public function testDashboardRejectsNonAdminUser(): void
    {
        $client = $this->createAuthenticatedClient(role: 'CLIENT');

        $client->request('GET', '/api/dashboard');

        $this->assertResponseStatusCodeSame(403);
    }

    public function testDashboardReturnsDataForAdmin(): void
    {
        $client = $this->createAdminClient();

        $client->request('GET', '/api/dashboard');

        $this->assertResponseIsSuccessful();
        $data = json_decode($client->getResponse()->getContent(), true);
        $this->assertArrayHasKey('totalClients', $data);
    }
}