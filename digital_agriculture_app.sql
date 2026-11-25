-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Nov 02, 2026 at 05:15 PM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.1.25

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `digital_agriculture_app`
--

-- --------------------------------------------------------

--
-- Table structure for table `admins`
--

CREATE TABLE `admins` (
  `admin_id` int(11) NOT NULL,
  `admin_fname` varchar(255) NOT NULL,
  `admin_lname` varchar(255) NOT NULL,
  `admin_username` varchar(255) NOT NULL,
  `admin_email` varchar(255) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `admin_datereg` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `admins`
--

INSERT INTO `admins` (`admin_id`, `admin_fname`, `admin_lname`, `admin_username`, `admin_email`, `password_hash`, `admin_datereg`) VALUES
(1, 'samuel', 'isogie', 'wisdoman', 'samuelisogie222@gmail.com', 'scrypt:32768:8:1$VeKLIbR4ki6TQQxm$74e7d307e60b289b72c52231f35971f98c4e465a5c2b8a545ec2f91275a5a408c92dff76d97e90ead105e2dfa5753e45db8c97377ab2acf7a8f72282af8cee95', '2026-10-27 12:59:37');

-- --------------------------------------------------------

--
-- Table structure for table `alembic_version`
--

CREATE TABLE `alembic_version` (
  `version_num` varchar(32) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `alembic_version`
--

INSERT INTO `alembic_version` (`version_num`) VALUES
('c84a1f2e7b39');

-- --------------------------------------------------------

--
-- Table structure for table `bank_account`
--

CREATE TABLE `bank_account` (
  `bank_account_id` int(11) NOT NULL,
  `bank_name` varchar(100) NOT NULL,
  `account_name` varchar(150) NOT NULL,
  `account_number` varchar(10) NOT NULL,
  `farmer_id` int(11) DEFAULT NULL,
  `transporter_id` int(11) DEFAULT NULL
) ;

--
-- Dumping data for table `bank_account`
--

INSERT INTO `bank_account` (`bank_account_id`, `bank_name`, `account_name`, `account_number`, `farmer_id`, `transporter_id`) VALUES
(1, 'ecobank', 'samuelisogie', '1014694790', NULL, 1),
(2, 'ecobank', 'samuelisogie', '1014694790', 1, NULL),
(3, 'ecobank', 'samuelisogie', '1014694790', 2, NULL),
(4, 'opay', 'wisdoman', '9053013549', 8, NULL),
(5, 'opay', 'wisdoman', '9053013549', NULL, 3);

-- --------------------------------------------------------

--
-- Table structure for table `cart_reservation`
--

CREATE TABLE `cart_reservation` (
  `reservation_id` int(11) NOT NULL,
  `quantity` int(11) NOT NULL,
  `customer_id` int(11) NOT NULL,
  `product_id` int(11) NOT NULL,
  `order_id` int(11) DEFAULT NULL
) ;

--
-- Dumping data for table `cart_reservation`
--

INSERT INTO `cart_reservation` (`reservation_id`, `quantity`, `customer_id`, `product_id`, `order_id`) VALUES
(2, 4, 1, 7, 9);

-- --------------------------------------------------------

--
-- Table structure for table `category`
--

CREATE TABLE `category` (
  `category_id` int(11) NOT NULL,
  `category_name` varchar(100) NOT NULL,
  `description` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `category`
--

INSERT INTO `category` (`category_id`, `category_name`, `description`) VALUES
(1, 'grains', NULL),
(2, 'livestock', NULL),
(3, 'fruits', NULL),
(4, 'vegetables', NULL),
(5, 'tubers', NULL),
(6, 'millet', NULL);

-- --------------------------------------------------------

--
-- Table structure for table `customers`
--

CREATE TABLE `customers` (
  `cust_id` int(11) NOT NULL,
  `cust_fname` varchar(255) NOT NULL,
  `cust_lname` varchar(255) NOT NULL,
  `cust_uname` varchar(255) NOT NULL,
  `cust_email` varchar(255) NOT NULL,
  `cust_address` varchar(255) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `cust_phone` varchar(20) NOT NULL,
  `cust_datereg` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `customers`
--

INSERT INTO `customers` (`cust_id`, `cust_fname`, `cust_lname`, `cust_uname`, `cust_email`, `cust_address`, `password_hash`, `cust_phone`, `cust_datereg`) VALUES
(1, 'Isogie', 'Samuel', 'samuelisogie222@gmail.com', 'samuelisogie222@gmail.com', '7 Delta Street', 'scrypt:32768:8:1$GIRohOChKIoqzWDe$5dc14189fcbfaa8988563c5d0c72c75b59c960f7710c251830af6d44a9ffb63f673af65e08221e8efcfd209a9272b4097c5b031c7adf864b55ccdd30754e7927', '2147483647', '2026-10-18 13:11:28'),
(2, 'David', 'lo', 'bulk', 'bulk@gmail.com', 'no 7 alaje gracelandestate', 'scrypt:32768:8:1$nY2AddbsCIylFJyp$e60ef1e81363f23e22c81bc6d68e5a13b1f4986085632acf0937212162344eed471aaa49ba625dee43d983093326dcf80b5474aaf4c70643718c2d16ad1da3d0', '2147483647', '2026-10-27 12:40:31'),
(21, 'saa', 'ekedd', 'wisdoman', 'maurocarless9@gmail.com', 'no 7 alaje gracelandestate', 'scrypt:32768:8:1$USnuCLdQp5hLB15v$ceafee6b43b579c91e844a5bb86b55687d20bca2e2fcbd132005d9f932606d0b928c00bc88ecd0be0edbc453c5edc0f9dbe794c6c9e006ed1b914ed0e814ea78', '0909090909', '2026-11-02 12:44:47'),
(22, 'saa', 'ekedd', 'wisdoman', 'maurocarless7@gmail.com', 'no 7 alaje gracelandestate', 'scrypt:32768:8:1$ReP1jqW5BnV5JtIT$42b52d93f668c517c045803505160edc6369c13275591e208b8d5d291c8b63f908848389a72102e92458b66d802bcf47b63c252b3f909851c057e749aa1ceece', '0909090909', '2026-11-02 15:32:41');

-- --------------------------------------------------------

--
-- Table structure for table `customer_order`
--

CREATE TABLE `customer_order` (
  `order_id` int(11) NOT NULL,
  `order_date` datetime NOT NULL,
  `status` enum('pending','confirmed','processing','shipped','delivered','cancelled') NOT NULL,
  `delivery_address` varchar(255) NOT NULL,
  `total_amount` decimal(12,2) NOT NULL,
  `customer_id` int(11) NOT NULL,
  `transporter_id` int(11) DEFAULT NULL,
  `delivery_fee` decimal(12,2) NOT NULL DEFAULT 0.00,
  `delivery_fee_quoted` tinyint(1) NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `customer_order`
--

INSERT INTO `customer_order` (`order_id`, `order_date`, `status`, `delivery_address`, `total_amount`, `customer_id`, `transporter_id`, `delivery_fee`, `delivery_fee_quoted`) VALUES
(3, '2026-11-02 03:54:09', 'confirmed', '7 Delta Street', 77000.00, 1, NULL, 0.00, 0),
(4, '2026-11-02 04:37:43', 'delivered', 'lagos ikeja agege', 20000.00, 1, 1, 60.00, 1),
(5, '2026-11-02 06:39:13', 'delivered', 'no 7 grace', 710150.00, 1, 1, 600000.00, 1),
(6, '2026-11-02 06:45:15', 'pending', 'abuja', 710150.00, 1, NULL, 700000.00, 1),
(7, '2026-11-02 11:35:22', 'pending', 'lagos', 720650.00, 1, NULL, 800000.00, 1),
(8, '2026-11-02 13:00:16', 'delivered', 'jos', 720750.00, 21, 1, 70000.00, 1),
(9, '2026-11-02 14:00:50', 'pending', 'ilorin', 200.00, 1, NULL, 1000000.00, 1),
(10, '2026-11-02 14:05:39', 'delivered', 'abuja', 40000.00, 1, 4, 50.00, 1),
(11, '2026-11-02 15:34:10', 'delivered', 'tafa', 500.00, 22, 3, 8000000.00, 1);

-- --------------------------------------------------------

--
-- Table structure for table `delivery_confirmation`
--

CREATE TABLE `delivery_confirmation` (
  `confirmation_id` int(11) NOT NULL,
  `confirmer_type` varchar(20) NOT NULL,
  `confirmer_id` int(11) NOT NULL,
  `confirmed_at` datetime NOT NULL,
  `order_id` int(11) NOT NULL
) ;

--
-- Dumping data for table `delivery_confirmation`
--

INSERT INTO `delivery_confirmation` (`confirmation_id`, `confirmer_type`, `confirmer_id`, `confirmed_at`, `order_id`) VALUES
(1, 'transporter', 1, '2026-11-02 05:17:20', 4),
(2, 'customer', 1, '2026-11-02 05:19:10', 4),
(3, 'farmer', 1, '2026-11-02 06:26:11', 4),
(4, 'transporter', 1, '2026-11-02 11:40:39', 5),
(5, 'customer', 1, '2026-11-02 11:41:23', 5),
(6, 'farmer', 2, '2026-11-02 11:44:01', 5),
(7, 'farmer', 1, '2026-11-02 11:49:35', 5),
(8, 'transporter', 1, '2026-11-02 13:06:19', 8),
(9, 'farmer', 1, '2026-11-02 13:06:29', 8),
(10, 'customer', 21, '2026-11-02 13:06:54', 8),
(11, 'farmer', 2, '2026-11-02 13:07:37', 8),
(12, 'farmer', 1, '2026-11-02 15:41:06', 10),
(13, 'transporter', 4, '2026-11-02 15:50:37', 10),
(14, 'customer', 1, '2026-11-02 15:50:56', 10),
(15, 'farmer', 2, '2026-11-02 15:52:05', 11),
(16, 'transporter', 3, '2026-11-02 15:52:40', 11),
(17, 'customer', 22, '2026-11-02 15:54:10', 11);

-- --------------------------------------------------------

--
-- Table structure for table `farmers`
--

CREATE TABLE `farmers` (
  `fam_id` int(11) NOT NULL,
  `fam_fname` varchar(255) NOT NULL,
  `fam_lname` varchar(255) NOT NULL,
  `fam_uname` varchar(255) NOT NULL,
  `fam_email` varchar(255) NOT NULL,
  `fam_address` varchar(255) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `fam_phone` varchar(20) NOT NULL,
  `fam_datereg` datetime DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `farmers`
--

INSERT INTO `farmers` (`fam_id`, `fam_fname`, `fam_lname`, `fam_uname`, `fam_email`, `fam_address`, `password_hash`, `fam_phone`, `fam_datereg`, `is_active`) VALUES
(1, 'Isogie', 'Samuel', 'wisdoman', 'samuelisogie222@gmail.com', 'no 8nffhdh kaduna london', 'scrypt:32768:8:1$kOBHflmXFc0m4lQZ$348f47956b90072fa92d44ee1058481bd23d23e877e9e5749111475e9f73e1cb0d5a0dcaccb40fed9301561266b7ee96e596b53e60f25a9c0cb084796cc844d2', '2147483647', '2026-10-17 22:18:03', 1),
(2, 'Isogie', 'Samuel', 'men', 'samuelisogie123@gmail.com', '7 Delta Street', 'scrypt:32768:8:1$D6nbdtYxsj6Ca5dT$7c415c11b9c7605213a86a13309127aeb57e06ec0aed6af01b58d983de645dab66b3b73cc6d1dbdbf4aaeabfd62325c282f82f92d1ec1fb5f5bed838812cbddd', '2147483647', '2026-10-25 20:26:41', 1),
(3, 'david', 'william', 'bulk', 'bulk@gmail.com', 'no 7 alaje gracelandestate', 'scrypt:32768:8:1$FXqQ4Iw0dhzPRSL5$fa14d265ed9637bc497c0974220d0174ded43abef1a8017c8500930ecc8f253146e3b912d558e4e11b6c6b1385d29c6e1785bfd691e2d000c08c50e1cf86d658', '903097777', '2026-10-27 12:33:53', 0),
(4, 'david', 'william', 'bulk', 'bulk1@gmail.com', 'no 7 alaje gracelandestate', 'scrypt:32768:8:1$idxr2LRrgMMOEdwL$3e15cddefc84fbe60200d64f11878a3eef21d175d8150234176c7ba793fc599cd8af6d17f6e50958c0e1190a39306d31089626fc56951211dfa2c27eb3e9d17c', '903097777', '2026-10-29 18:10:18', 0),
(5, 'david', 'william', 'bulk', 'bulk11@gmail.com', 'no 7 alaje gracelandestate', 'scrypt:32768:8:1$5TU2fG3LAAzRAP0V$f1782a8c8e3fad7b68f62ba4a91a6c5c2521e44a7980a68ff61fc202037c40904fa52f0b6837243444c24ceb73e7565fda83a1d5301d9f33959d9e9e672d688f', '903097777', '2026-11-01 13:02:58', 0),
(6, 'david', 'william', 'bulk', 'maurocarlesse9@gmail.com', 'no 7 alaje gracelandestate', 'scrypt:32768:8:1$8fGAhML9UR7YUH8W$20470804fbc8e4d1e0306b205ce41ff839c7430ea3c19bca94e2f84988005a8a881ffc3c7b0c778a49bd9595a70a60cacb60107387995adcf5aeea8ec0859011', '0903097777', '2026-11-02 03:14:39', 0),
(8, 'michael', 'Samuel', 'aye', 'samuelisogie@gmail.com', '7 Delta Street', 'scrypt:32768:8:1$oCVBEWXkXPN4UDw0$b82d2df8d4d3c95e7b40f56453431ae0cb1a4aa712aed0ac8a2f9e535a0e2ef2b9c0bde580f6017b79447d66b09062375b24a617d52931072ef793ff255b1871', '0903097777', '2026-11-02 15:29:54', 1);

-- --------------------------------------------------------

--
-- Table structure for table `order_item`
--

CREATE TABLE `order_item` (
  `order_item_id` int(11) NOT NULL,
  `quantity` int(11) NOT NULL,
  `unit_price` decimal(10,2) NOT NULL,
  `subtotal` decimal(12,2) NOT NULL,
  `order_id` int(11) NOT NULL,
  `product_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `order_item`
--

INSERT INTO `order_item` (`order_item_id`, `quantity`, `unit_price`, `subtotal`, `order_id`, `product_id`) VALUES
(2, 1, 20000.00, 20000.00, 3, 1),
(3, 1, 50000.00, 50000.00, 3, 2),
(4, 1, 7000.00, 7000.00, 3, 3),
(5, 1, 20000.00, 20000.00, 4, 1),
(6, 1, 700000.00, 700000.00, 5, 10),
(7, 1, 10000.00, 10000.00, 5, 5),
(8, 2, 50.00, 100.00, 5, 7),
(9, 1, 50.00, 50.00, 5, 8),
(10, 1, 700000.00, 700000.00, 6, 10),
(11, 1, 10000.00, 10000.00, 6, 5),
(12, 2, 50.00, 100.00, 6, 7),
(13, 1, 50.00, 50.00, 6, 8),
(14, 1, 700000.00, 700000.00, 7, 10),
(15, 2, 10000.00, 20000.00, 7, 5),
(16, 2, 50.00, 100.00, 7, 7),
(17, 1, 50.00, 50.00, 7, 8),
(18, 1, 500.00, 500.00, 7, 9),
(19, 1, 700000.00, 700000.00, 8, 10),
(20, 2, 10000.00, 20000.00, 8, 5),
(21, 4, 50.00, 200.00, 8, 7),
(22, 1, 50.00, 50.00, 8, 8),
(23, 1, 500.00, 500.00, 8, 9),
(24, 4, 50.00, 200.00, 9, 7),
(25, 4, 10000.00, 40000.00, 10, 6),
(26, 1, 500.00, 500.00, 11, 9);

-- --------------------------------------------------------

--
-- Table structure for table `payment`
--

CREATE TABLE `payment` (
  `payment_id` int(11) NOT NULL,
  `reference` varchar(100) NOT NULL,
  `amount_kobo` int(11) NOT NULL,
  `currency` varchar(3) NOT NULL,
  `status` varchar(20) NOT NULL,
  `created_at` datetime NOT NULL,
  `order_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `payment`
--

INSERT INTO `payment` (`payment_id`, `reference`, `amount_kobo`, `currency`, `status`, `created_at`, `order_id`) VALUES
(1, 'NIGO-595eb57598814516b37d5a4d524eab53', 7700000, 'NGN', 'successful', '2026-11-02 03:54:09', 3),
(2, 'NIGO-3572176ce72b4d42b49cabb30b9fd51b', 2006000, 'NGN', 'successful', '2026-11-02 04:41:27', 4),
(3, 'NIGO-08ea262403514dfda15522defc88497b', 131015000, 'NGN', 'failed', '2026-11-02 06:45:46', 5),
(4, 'NIGO-7d9bb7431afb4b0e89fd849522b36987', 131015000, 'NGN', 'successful', '2026-11-02 11:36:59', 5),
(5, 'NIGO-09d3b2b74a1540328ca56f17bdbe3211', 79075000, 'NGN', 'successful', '2026-11-02 13:02:04', 8),
(6, 'NIGO-7ed4f448cdf640deae5b81f6e5eadcc9', 100020000, 'NGN', 'pending', '2026-11-02 14:02:14', 9),
(7, 'NIGO-3b70ac542fdf4769b8c56051fd8dadb6', 4005000, 'NGN', 'successful', '2026-11-02 14:06:15', 10),
(8, 'NIGO-0d339fa5be64497ea9e5daf450d74925', 800050000, 'NGN', 'successful', '2026-11-02 15:39:03', 11);

-- --------------------------------------------------------

--
-- Table structure for table `payout`
--

CREATE TABLE `payout` (
  `payout_id` int(11) NOT NULL,
  `gross_amount` decimal(12,2) NOT NULL,
  `commission_amount` decimal(12,2) NOT NULL,
  `net_amount` decimal(12,2) NOT NULL,
  `status` varchar(20) NOT NULL,
  `external_reference` varchar(100) DEFAULT NULL,
  `created_at` datetime NOT NULL,
  `paid_at` datetime DEFAULT NULL,
  `order_id` int(11) NOT NULL,
  `farmer_id` int(11) DEFAULT NULL,
  `transporter_id` int(11) DEFAULT NULL
) ;

--
-- Dumping data for table `payout`
--

INSERT INTO `payout` (`payout_id`, `gross_amount`, `commission_amount`, `net_amount`, `status`, `external_reference`, `created_at`, `paid_at`, `order_id`, `farmer_id`, `transporter_id`) VALUES
(1, 20000.00, 1000.00, 19000.00, 'paid', 'for last order', '2026-11-02 04:41:38', '2026-11-02 11:50:40', 4, 1, NULL),
(2, 60.00, 3.00, 57.00, 'paid', 'for order to lagos', '2026-11-02 04:45:06', '2026-11-02 04:48:15', 4, NULL, 1),
(3, 700050.00, 35002.50, 665047.50, 'paid', 'for last sales', '2026-11-02 11:37:36', '2026-11-02 11:51:14', 5, 2, NULL),
(4, 10100.00, 505.00, 9595.00, 'paid', 'for last order', '2026-11-02 11:37:36', '2026-11-02 11:50:52', 5, 1, NULL),
(5, 600000.00, 30000.00, 570000.00, 'paid', 'for last order', '2026-11-02 11:39:24', '2026-11-02 11:51:30', 5, NULL, 1),
(6, 700550.00, 35027.50, 665522.50, 'pending', NULL, '2026-11-02 13:02:30', NULL, 8, 2, NULL),
(7, 20200.00, 1010.00, 19190.00, 'pending', NULL, '2026-11-02 13:02:30', NULL, 8, 1, NULL),
(8, 70000.00, 3500.00, 66500.00, 'pending', NULL, '2026-11-02 13:04:56', NULL, 8, NULL, 1),
(9, 40000.00, 2000.00, 38000.00, 'pending', NULL, '2026-11-02 14:06:26', NULL, 10, 1, NULL),
(10, 50.00, 2.50, 47.50, 'pending', NULL, '2026-11-02 15:36:02', NULL, 10, NULL, 4),
(11, 500.00, 25.00, 475.00, 'paid', 'for last order', '2026-11-02 15:39:26', '2026-11-02 15:56:02', 11, 2, NULL),
(12, 8000000.00, 400000.00, 7600000.00, 'paid', 'for last order', '2026-11-02 15:48:12', '2026-11-02 15:55:46', 11, NULL, 3);

-- --------------------------------------------------------

--
-- Table structure for table `product`
--

CREATE TABLE `product` (
  `product_id` int(11) NOT NULL,
  `product_name` varchar(150) NOT NULL,
  `description` text DEFAULT NULL,
  `price` decimal(10,2) NOT NULL,
  `quantity` int(11) NOT NULL,
  `unit` varchar(30) NOT NULL,
  `status` enum('available','out_of_stock','inactive') NOT NULL,
  `farmer_id` int(11) NOT NULL,
  `category_id` int(11) NOT NULL,
  `location` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `product`
--

INSERT INTO `product` (`product_id`, `product_name`, `description`, `price`, `quantity`, `unit`, `status`, `farmer_id`, `category_id`, `location`) VALUES
(1, 'basket of scottish', 'hhhhh', 20000.00, 5, 'kg', 'inactive', 1, 4, NULL),
(2, 'rice', 'swetable for towo', 50000.00, 70, 'kg', 'inactive', 2, 1, NULL),
(3, 'cocaine', 'white', 7000.00, 50, 'kg', 'inactive', 3, 1, NULL),
(5, 'pepper', 'clean and fresh', 10000.00, 5, 'kg', 'available', 1, 4, NULL),
(6, 'carrot', 'goood', 10000.00, 0, 'kg', 'out_of_stock', 1, 3, NULL),
(7, 'yam', 'sharp', 50.00, 4, 'kg', 'available', 1, 5, NULL),
(8, 'onions', 'hi', 50.00, 3, 'kg', 'available', 2, 3, NULL),
(9, 'potatoe', 'hresh', 500.00, 776, 'kg', 'available', 2, 3, NULL),
(10, 'pineaplle', '77', 700000.00, 7, 'kg', 'available', 2, 5, NULL),
(11, 'potatoe', 'fresh', 100.00, 70, 'kg', 'available', 8, 3, 'ajah lagos');

-- --------------------------------------------------------

--
-- Table structure for table `product_picture`
--

CREATE TABLE `product_picture` (
  `picture_id` int(11) NOT NULL,
  `image_url` varchar(500) NOT NULL,
  `is_primary` tinyint(1) NOT NULL,
  `product_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `product_picture`
--

INSERT INTO `product_picture` (`picture_id`, `image_url`, `is_primary`, `product_id`) VALUES
(1, 'uploads/bae8992cb40044b38a490cb78573c4d3.png', 1, 1),
(2, 'uploads/09bf642a5ecd48ceaf40ef22723b50b1.jpeg', 1, 2),
(3, 'uploads/0663da108f394e20bb57dd3488a6c5e2.webp', 1, 3),
(4, 'uploads/c349eb378a8248c9b5573bc096a85f2d.jpg', 1, 5),
(5, 'uploads/7f61f2b65fe2499cb885cb53b4b52e48.jpg', 1, 6),
(6, 'uploads/f852dd4b125449f2a0a06ea0c6c5ad2f.jpg', 1, 7),
(7, 'uploads/bd226aec1e2b45fcba70971019cd055c.jpg', 1, 8),
(8, 'uploads/e419872332cd47b7b848d0aa8c6888c3.jpg', 1, 9),
(9, 'uploads/995d6f84cf7a4a7a9764533d2b7714f8.jpg', 1, 10),
(10, 'uploads/b2c7040bbe624c519efb56700b2dc6f2.jpg', 1, 11);

-- --------------------------------------------------------

--
-- Table structure for table `transporters`
--

CREATE TABLE `transporters` (
  `trans_id` int(11) NOT NULL,
  `trans_fname` varchar(255) NOT NULL,
  `trans_lname` varchar(255) NOT NULL,
  `trans_uname` varchar(255) NOT NULL,
  `trans_email` varchar(255) NOT NULL,
  `trans_address` varchar(255) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `trans_phone` varchar(20) NOT NULL,
  `trans_datereg` datetime DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `transporters`
--

INSERT INTO `transporters` (`trans_id`, `trans_fname`, `trans_lname`, `trans_uname`, `trans_email`, `trans_address`, `password_hash`, `trans_phone`, `trans_datereg`, `is_active`) VALUES
(1, 'Isogie', 'Samuel', 'wisdoman', 'samuelisogie222@gmail.com', '7 Delta Street', 'scrypt:32768:8:1$gX9olBkT8Ryj4UpY$09ef465f5a3eb29368783fc1297be59c98117afd32275692d7a79d82a18125e99484368814aa353a15fcae82da21beb9a8cf3ddbea90cded75dbe7857b81460a', '2147483647', '2026-10-18 13:45:46', 1),
(2, 'bulk', 'david', 'bulk', 'bulk@gmail.com', 'no 7 alaje gracelandestate', 'scrypt:32768:8:1$einEhNljomYgmWJc$2aeeec141d43ea3067ceaaa4db8f04e223a42297b92066efc3e86ddc7daf3fd0f2de0fcfc9efd033cfc38f635c0270c167f1db02acdd3d9c3c685e993bce7b22', '2147483647', '2026-10-27 12:42:46', 1),
(3, 'dddd', 'david', 'bulk', 'bulk11@gmail.com', 'no 7 alaje gracelandestate', 'scrypt:32768:8:1$NYgwhtng3Ksaq0YH$c3bc66c104c4ca39f68dedd4e719d7c2bc94b64944490787b170afe7e32e2071301c2af37f40705bca87cf056230b36031779a7c965808d46fc489b742f34718', '2147483647', '2026-11-01 13:11:52', 1),
(4, 'dddd', 'david', 'bulk', 'bulk7@gmail.com', 'no 7 alaje gracelandestate', 'scrypt:32768:8:1$bxrF7P6prA7VFFdG$2ff3b6e9d0a36470366381e27740a4b885694465f5073d0c7ec604d977ec4f3f9ee8bd63bb648489d73ca676a51514010e417cab0eb2008bb1b4a39fe6abe83b', '0890890909089089', '2026-11-02 15:34:57', 1);

-- --------------------------------------------------------

--
-- Table structure for table `transporter_order_response`
--

CREATE TABLE `transporter_order_response` (
  `response_id` int(11) NOT NULL,
  `response` varchar(20) NOT NULL,
  `created_at` datetime NOT NULL,
  `order_id` int(11) NOT NULL,
  `transporter_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `transporter_order_response`
--

INSERT INTO `transporter_order_response` (`response_id`, `response`, `created_at`, `order_id`, `transporter_id`) VALUES
(1, 'accepted', '2026-11-02 04:45:06', 4, 1),
(2, 'accepted', '2026-11-02 11:39:23', 5, 1),
(3, 'accepted', '2026-11-02 13:04:56', 8, 1),
(4, 'declined', '2026-11-02 14:09:57', 10, 1),
(5, 'accepted', '2026-11-02 15:36:02', 10, 4),
(6, 'accepted', '2026-11-02 15:48:12', 11, 3);

--
-- Indexes for dumped tables
--

--
-- Indexes for table `admins`
--
ALTER TABLE `admins`
  ADD PRIMARY KEY (`admin_id`);

--
-- Indexes for table `alembic_version`
--
ALTER TABLE `alembic_version`
  ADD PRIMARY KEY (`version_num`);

--
-- Indexes for table `bank_account`
--
ALTER TABLE `bank_account`
  ADD PRIMARY KEY (`bank_account_id`),
  ADD UNIQUE KEY `farmer_id` (`farmer_id`),
  ADD UNIQUE KEY `transporter_id` (`transporter_id`);

--
-- Indexes for table `cart_reservation`
--
ALTER TABLE `cart_reservation`
  ADD PRIMARY KEY (`reservation_id`),
  ADD UNIQUE KEY `uq_cart_reservation_customer_product_order` (`customer_id`,`product_id`,`order_id`),
  ADD KEY `product_id` (`product_id`),
  ADD KEY `order_id` (`order_id`);

--
-- Indexes for table `category`
--
ALTER TABLE `category`
  ADD PRIMARY KEY (`category_id`),
  ADD UNIQUE KEY `category_name` (`category_name`);

--
-- Indexes for table `customers`
--
ALTER TABLE `customers`
  ADD PRIMARY KEY (`cust_id`);

--
-- Indexes for table `customer_order`
--
ALTER TABLE `customer_order`
  ADD PRIMARY KEY (`order_id`),
  ADD KEY `customer_id` (`customer_id`),
  ADD KEY `transporter_id` (`transporter_id`);

--
-- Indexes for table `delivery_confirmation`
--
ALTER TABLE `delivery_confirmation`
  ADD PRIMARY KEY (`confirmation_id`),
  ADD UNIQUE KEY `uq_delivery_confirmation_actor` (`order_id`,`confirmer_type`,`confirmer_id`);

--
-- Indexes for table `farmers`
--
ALTER TABLE `farmers`
  ADD PRIMARY KEY (`fam_id`),
  ADD UNIQUE KEY `fam_email` (`fam_email`);

--
-- Indexes for table `order_item`
--
ALTER TABLE `order_item`
  ADD PRIMARY KEY (`order_item_id`),
  ADD KEY `order_id` (`order_id`),
  ADD KEY `product_id` (`product_id`);

--
-- Indexes for table `payment`
--
ALTER TABLE `payment`
  ADD PRIMARY KEY (`payment_id`),
  ADD UNIQUE KEY `reference` (`reference`),
  ADD KEY `payment_ibfk_1` (`order_id`);

--
-- Indexes for table `payout`
--
ALTER TABLE `payout`
  ADD PRIMARY KEY (`payout_id`),
  ADD UNIQUE KEY `uq_payout_order_farmer` (`order_id`,`farmer_id`),
  ADD UNIQUE KEY `uq_payout_order_transporter` (`order_id`,`transporter_id`),
  ADD KEY `farmer_id` (`farmer_id`),
  ADD KEY `transporter_id` (`transporter_id`);

--
-- Indexes for table `product`
--
ALTER TABLE `product`
  ADD PRIMARY KEY (`product_id`),
  ADD KEY `category_id` (`category_id`),
  ADD KEY `farmer_id` (`farmer_id`);

--
-- Indexes for table `product_picture`
--
ALTER TABLE `product_picture`
  ADD PRIMARY KEY (`picture_id`),
  ADD KEY `product_id` (`product_id`);

--
-- Indexes for table `transporters`
--
ALTER TABLE `transporters`
  ADD PRIMARY KEY (`trans_id`),
  ADD UNIQUE KEY `trans_email` (`trans_email`);

--
-- Indexes for table `transporter_order_response`
--
ALTER TABLE `transporter_order_response`
  ADD PRIMARY KEY (`response_id`),
  ADD UNIQUE KEY `uq_transporter_order_response` (`order_id`,`transporter_id`),
  ADD KEY `transporter_id` (`transporter_id`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `admins`
--
ALTER TABLE `admins`
  MODIFY `admin_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT for table `bank_account`
--
ALTER TABLE `bank_account`
  MODIFY `bank_account_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `cart_reservation`
--
ALTER TABLE `cart_reservation`
  MODIFY `reservation_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `category`
--
ALTER TABLE `category`
  MODIFY `category_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=10;

--
-- AUTO_INCREMENT for table `customers`
--
ALTER TABLE `customers`
  MODIFY `cust_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=23;

--
-- AUTO_INCREMENT for table `customer_order`
--
ALTER TABLE `customer_order`
  MODIFY `order_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=12;

--
-- AUTO_INCREMENT for table `delivery_confirmation`
--
ALTER TABLE `delivery_confirmation`
  MODIFY `confirmation_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `farmers`
--
ALTER TABLE `farmers`
  MODIFY `fam_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=9;

--
-- AUTO_INCREMENT for table `order_item`
--
ALTER TABLE `order_item`
  MODIFY `order_item_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=27;

--
-- AUTO_INCREMENT for table `payment`
--
ALTER TABLE `payment`
  MODIFY `payment_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=9;

--
-- AUTO_INCREMENT for table `payout`
--
ALTER TABLE `payout`
  MODIFY `payout_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `product`
--
ALTER TABLE `product`
  MODIFY `product_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=12;

--
-- AUTO_INCREMENT for table `product_picture`
--
ALTER TABLE `product_picture`
  MODIFY `picture_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=11;

--
-- AUTO_INCREMENT for table `transporters`
--
ALTER TABLE `transporters`
  MODIFY `trans_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT for table `transporter_order_response`
--
ALTER TABLE `transporter_order_response`
  MODIFY `response_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `bank_account`
--
ALTER TABLE `bank_account`
  ADD CONSTRAINT `bank_account_ibfk_1` FOREIGN KEY (`farmer_id`) REFERENCES `farmers` (`fam_id`),
  ADD CONSTRAINT `bank_account_ibfk_2` FOREIGN KEY (`transporter_id`) REFERENCES `transporters` (`trans_id`);

--
-- Constraints for table `cart_reservation`
--
ALTER TABLE `cart_reservation`
  ADD CONSTRAINT `cart_reservation_ibfk_1` FOREIGN KEY (`customer_id`) REFERENCES `customers` (`cust_id`),
  ADD CONSTRAINT `cart_reservation_ibfk_2` FOREIGN KEY (`product_id`) REFERENCES `product` (`product_id`),
  ADD CONSTRAINT `cart_reservation_ibfk_3` FOREIGN KEY (`order_id`) REFERENCES `customer_order` (`order_id`);

--
-- Constraints for table `customer_order`
--
ALTER TABLE `customer_order`
  ADD CONSTRAINT `customer_order_ibfk_1` FOREIGN KEY (`customer_id`) REFERENCES `customers` (`cust_id`),
  ADD CONSTRAINT `customer_order_ibfk_2` FOREIGN KEY (`transporter_id`) REFERENCES `transporters` (`trans_id`);

--
-- Constraints for table `delivery_confirmation`
--
ALTER TABLE `delivery_confirmation`
  ADD CONSTRAINT `delivery_confirmation_ibfk_1` FOREIGN KEY (`order_id`) REFERENCES `customer_order` (`order_id`);

--
-- Constraints for table `order_item`
--
ALTER TABLE `order_item`
  ADD CONSTRAINT `order_item_ibfk_1` FOREIGN KEY (`order_id`) REFERENCES `customer_order` (`order_id`),
  ADD CONSTRAINT `order_item_ibfk_2` FOREIGN KEY (`product_id`) REFERENCES `product` (`product_id`);

--
-- Constraints for table `payment`
--
ALTER TABLE `payment`
  ADD CONSTRAINT `payment_ibfk_1` FOREIGN KEY (`order_id`) REFERENCES `customer_order` (`order_id`);

--
-- Constraints for table `payout`
--
ALTER TABLE `payout`
  ADD CONSTRAINT `payout_ibfk_1` FOREIGN KEY (`farmer_id`) REFERENCES `farmers` (`fam_id`),
  ADD CONSTRAINT `payout_ibfk_2` FOREIGN KEY (`order_id`) REFERENCES `customer_order` (`order_id`),
  ADD CONSTRAINT `payout_ibfk_3` FOREIGN KEY (`transporter_id`) REFERENCES `transporters` (`trans_id`);

--
-- Constraints for table `product`
--
ALTER TABLE `product`
  ADD CONSTRAINT `product_ibfk_1` FOREIGN KEY (`category_id`) REFERENCES `category` (`category_id`),
  ADD CONSTRAINT `product_ibfk_2` FOREIGN KEY (`farmer_id`) REFERENCES `farmers` (`fam_id`);

--
-- Constraints for table `product_picture`
--
ALTER TABLE `product_picture`
  ADD CONSTRAINT `product_picture_ibfk_1` FOREIGN KEY (`product_id`) REFERENCES `product` (`product_id`);

--
-- Constraints for table `transporter_order_response`
--
ALTER TABLE `transporter_order_response`
  ADD CONSTRAINT `transporter_order_response_ibfk_1` FOREIGN KEY (`order_id`) REFERENCES `customer_order` (`order_id`),
  ADD CONSTRAINT `transporter_order_response_ibfk_2` FOREIGN KEY (`transporter_id`) REFERENCES `transporters` (`trans_id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
