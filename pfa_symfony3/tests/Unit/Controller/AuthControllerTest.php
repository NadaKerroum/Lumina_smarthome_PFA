<?php

namespace App\Tests\Unit\Controller;

use App\Controller\auth\AuthController;
use App\Repository\auth\IUser;
use Lexik\Bundle\JWTAuthenticationBundle\Services\JWTTokenManagerInterface;
use PHPUnit\Framework\TestCase;
use Symfony\Component\HttpFoundation\Request;
use Symfony\Component\PasswordHasher\Hasher\UserPasswordHasherInterface;

class AuthControllerTest extends TestCase
{
    private IUser $userRepository;
    private JWTTokenManagerInterface $jwtManager;
    private UserPasswordHasherInterface $passwordHasher;

    private AuthController $controller;

    protected function setUp(): void
    {
        $this->userRepository = $this->createMock(IUser::class);
        $this->jwtManager = $this->createMock(JWTTokenManagerInterface::class);
        $this->passwordHasher = $this->createMock(
            UserPasswordHasherInterface::class
        );

        $this->controller = new AuthController(
            $this->userRepository,
            $this->jwtManager,
            $this->passwordHasher
        );
    }

    public function testLoginWithoutEmailAndPassword(): void
    {
        $request = new Request(
            [],
            [],
            [],
            [],
            [],
            [],
            json_encode([])
        );

        $response = $this->controller->login($request);

        $this->assertSame(400, $response->getStatusCode());

        $data = json_decode($response->getContent(), true);

        $this->assertSame(
            'Email et mot de passe requis',
            $data['message']
        );
    }

    public function testLoginWithInvalidCredentials(): void
    {
        $this->userRepository
            ->expects($this->once())
            ->method('login')
            ->willReturn(null);

        $request = new Request(
            [],
            [],
            [],
            [],
            [],
            [],
            json_encode([
                'email' => 'test@test.com',
                'password' => 'wrongpassword'
            ])
        );

        $response = $this->controller->login($request);

        $this->assertSame(401, $response->getStatusCode());

        $data = json_decode($response->getContent(), true);

        $this->assertFalse($data['authenticated']);
        $this->assertSame(
            'Identifiants invalides',
            $data['message']
        );
    }
}