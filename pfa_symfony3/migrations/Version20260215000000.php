<?php

declare(strict_types=1);

namespace DoctrineMigrations;

use Doctrine\DBAL\Schema\Schema;
use Doctrine\Migrations\AbstractMigration;

/**
 * Creates the missing password_setup_token table
 */
final class Version20260215000000 extends AbstractMigration
{
    public function getDescription(): string
    {
        return 'Create password_setup_token table';
    }

    public function up(Schema $schema): void
    {
        $this->addSql('CREATE TABLE password_setup_token (id INT AUTO_INCREMENT NOT NULL, user_id INT NOT NULL, token VARCHAR(255) NOT NULL, expires_at DATETIME NOT NULL, used TINYINT(1) DEFAULT 0 NOT NULL, UNIQUE INDEX token (token), INDEX fk_password_setup_token_user (user_id), PRIMARY KEY(id)) DEFAULT CHARACTER SET utf8mb4 COLLATE `utf8mb4_unicode_ci` ENGINE = InnoDB');
        $this->addSql('ALTER TABLE password_setup_token ADD CONSTRAINT fk_password_setup_token_user FOREIGN KEY (user_id) REFERENCES utilisateur (id) ON DELETE CASCADE');
    }

    public function down(Schema $schema): void
    {
        $this->addSql('ALTER TABLE password_setup_token DROP FOREIGN KEY fk_password_setup_token_user');
        $this->addSql('DROP TABLE password_setup_token');
    }
}