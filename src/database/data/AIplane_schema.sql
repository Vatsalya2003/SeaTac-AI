-- AIplane_schema.sql: the table layout of Team 6's AIplane database (the previous cohort's), with no rows.
--
-- Copied from Team 6's mysqldump AIplane.sql, which also held Port flight records and was removed from the repo in
-- December 2026. Only its three CREATE TABLE statements are kept, unchanged apart from the AUTO_INCREMENT counters.
-- There is no CREATE DATABASE, USE or DROP statement, so loading this file can't overwrite an existing database.
--
-- Used by src/database/scripts/build_aiplane_v2.py, which builds AIplane_v2 (the Port's current export in this
-- layout) for legacy mode and the backend tests.

SET NAMES utf8mb4;

CREATE TABLE `aircraft_type` (
  `aircraft_type` varchar(20) NOT NULL,
  `weight_class` varchar(10) DEFAULT NULL,
  `wake_category` varchar(10) DEFAULT NULL,
  `wingspan_ft` decimal(8,5) DEFAULT NULL,
  `wingspan_m` decimal(8,5) DEFAULT NULL,
  PRIMARY KEY (`aircraft_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `flight` (
  `id` int NOT NULL AUTO_INCREMENT,
  `call_sign` varchar(20) NOT NULL,
  `flight_ID` varchar(20) DEFAULT NULL,
  `aircraft_type` varchar(20) DEFAULT NULL,
  `flight_number` varchar(20) DEFAULT NULL,
  `aircraft_registration` varchar(20) DEFAULT NULL,
  `origin_airport` varchar(10) DEFAULT NULL,
  `destination_airport` varchar(10) DEFAULT NULL,
  `departure_procedure` varchar(50) DEFAULT NULL,
  `flight_origination_date` date DEFAULT NULL,
  `schedule_departure` datetime DEFAULT NULL,
  `actual_departure` datetime DEFAULT NULL,
  `schedule_arrival` datetime DEFAULT NULL,
  `actual_arrival` datetime DEFAULT NULL,
  `operation` enum('DEPARTURE','ARRIVAL') DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_flight_aircraft_type` (`aircraft_type`),
  KEY `idx_call_sign` (`call_sign`),
  CONSTRAINT `fk_flight_aircraft_type` FOREIGN KEY (`aircraft_type`) REFERENCES `aircraft_type` (`aircraft_type`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `flight_event` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT 'Unique ID per event',
  `call_sign` varchar(20) DEFAULT NULL COMMENT 'FK to flight.call_sign',
  `operation` enum('DEPARTURE','ARRIVAL') DEFAULT NULL COMMENT 'Flight operation type',

  `event_type` enum(
    'Scheduled_Off_Block',
    'Actual_Off_Block',
    'Movement_Area_Entrance',
    'Runway_Entrance',
    'Estimated_Take_Off',
    'Actual_Take_Off',
    'Scheduled_Take_Off',
    'Estimated_Landing',
    'Actual_Landing',
    'Runway_Exit',
    'Movement_Area_Exit',
    'Estimated_In_Block',
    'Actual_In_Block',
    'Boarding_Start',
    'North_Ramp_Enter',
    'North_Ramp_Exit',
    'South_Ramp_Enter',
    'South_Ramp_Exit'

  ) DEFAULT NULL COMMENT 'Type of operational event',
  `event_time` datetime DEFAULT NULL COMMENT 'Timestamp of event (US Pacific)',  
  `event_source` enum('AODB','ATC','Aerobahn','Filed') DEFAULT NULL COMMENT 'Data source of event',
  `location` varchar(50) DEFAULT NULL COMMENT 'Optional gate/runway/taxiway/ramp location',

  PRIMARY KEY (`id`),
  KEY `idx_event_call_sign` (`call_sign`),
  KEY `idx_event_type` (`event_type`),
  KEY `idx_event_time` (`event_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='Detailed timeline of flight operational events';
