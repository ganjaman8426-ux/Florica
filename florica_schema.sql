-- Схема БД PostgreSQL для эскроу-платформы Florica (Чадыр-Лунга, Молдова)
-- Источник: утверждённый документ florica.md

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 1. Справочник ролей
CREATE TABLE roles (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL,  -- 'client_b2c', 'client_b2b', 'contractor', 'partner', 'admin', 'coordinator'
    description TEXT
);

-- 2. Пользователи платформы
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    role_id INT REFERENCES roles(id) ON DELETE RESTRICT,
    is_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 3. Профили исполнителей (подрядчиков)
CREATE TABLE contractors (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    category VARCHAR(100) NOT NULL,  -- 'florist', 'decorator', 'balloon_designer', 'welder', 'supplier'
    company_name VARCHAR(255),
    bio TEXT,
    rating NUMERIC(3,2) DEFAULT 5.00,
    is_approved BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 4. Заказы (B2C и B2B HoReCa)
CREATE TABLE orders (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    client_id UUID REFERENCES users(id) ON DELETE SET NULL,
    contractor_id UUID REFERENCES contractors(id) ON DELETE SET NULL,
    order_type VARCHAR(50) NOT NULL,  -- 'b2c_retail', 'b2b_horeca_subscription', 'event_turnkey'
    status VARCHAR(50) NOT NULL DEFAULT 'created',
    total_amount NUMERIC(12,2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'MDL',
    delivery_address TEXT,
    scheduled_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 5. Эскроу-счета (безопасные сделки)
CREATE TABLE escrow_accounts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_id UUID REFERENCES orders(id) ON DELETE CASCADE UNIQUE,
    amount_held NUMERIC(12,2) NOT NULL,
    platform_commission NUMERIC(12,2) NOT NULL,
    contractor_payout NUMERIC(12,2) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'held',  -- 'held', 'released', 'refunded', 'disputed'
    funded_at TIMESTAMP WITH TIME ZONE,
    released_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 6. Финансовые транзакции
CREATE TABLE transactions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    escrow_id UUID REFERENCES escrow_accounts(id) ON DELETE SET NULL,
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    type VARCHAR(50) NOT NULL,  -- 'deposit', 'escrow_hold', 'escrow_release', 'platform_fee', 'partner_reward', 'refund'
    amount NUMERIC(12,2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'MDL',
    status VARCHAR(50) NOT NULL DEFAULT 'success',
    gateway_reference VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 7. Отчёты и акты выполненных работ (для разблокировки эскроу)
CREATE TABLE order_reports (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_id UUID REFERENCES orders(id) ON DELETE CASCADE,
    contractor_id UUID REFERENCES contractors(id) ON DELETE CASCADE,
    photo_urls TEXT[] NOT NULL,
    actor_statement TEXT,
    client_approved BOOLEAN DEFAULT NULL,
    coordinator_approved BOOLEAN DEFAULT FALSE,
    submitted_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    approved_at TIMESTAMP WITH TIME ZONE
);

-- 8. Двухуровневая партнёрская программа (B2B привлечение)
CREATE TABLE partner_referrals (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    partner_id UUID REFERENCES users(id) ON DELETE CASCADE,
    referred_client_id UUID REFERENCES users(id) ON DELETE CASCADE,
    commission_share_percent NUMERIC(5,2) DEFAULT 2.50,
    total_earned NUMERIC(12,2) DEFAULT 0.00,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
