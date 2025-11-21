-- ============================================================
-- Service Membership API - Database Triggers
-- ============================================================
-- This file contains database triggers for maintaining data integrity.
-- 
-- TRIGGER: increment_member_check_ins / increment_check_ins
-- PURPOSE: Automatically increment the total_check_ins counter on the 
--          member table whenever a new attendance record is inserted.
-- ============================================================


-- ============================================================
-- PostgreSQL Trigger (Preferred)
-- ============================================================
-- Run this if using PostgreSQL database

-- Step 1: Create the trigger function
CREATE OR REPLACE FUNCTION increment_member_check_ins()
RETURNS TRIGGER AS $$
BEGIN
    -- Increment the total_check_ins counter for the member
    UPDATE member 
    SET total_check_ins = total_check_ins + 1
    WHERE id = NEW.member_id;
    
    -- Return the new row (required for AFTER INSERT triggers)
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Step 2: Drop existing trigger if it exists (for idempotency)
DROP TRIGGER IF EXISTS trigger_increment_check_ins ON attendance;

-- Step 3: Create the trigger
CREATE TRIGGER trigger_increment_check_ins
    AFTER INSERT ON attendance
    FOR EACH ROW
    EXECUTE FUNCTION increment_member_check_ins();

-- Verify trigger was created (optional)
-- SELECT * FROM pg_trigger WHERE tgname = 'trigger_increment_check_ins';


-- ============================================================
-- SQLite Trigger (Alternative)
-- ============================================================
-- Uncomment and run this section if using SQLite database
-- Comment out the PostgreSQL section above first

/*
-- Drop existing trigger if it exists
DROP TRIGGER IF EXISTS increment_check_ins;

-- Create the trigger
CREATE TRIGGER increment_check_ins
    AFTER INSERT ON attendance
BEGIN
    UPDATE member 
    SET total_check_ins = total_check_ins + 1
    WHERE id = NEW.member_id;
END;
*/


-- ============================================================
-- Optional: Trigger for decrementing on DELETE
-- ============================================================
-- This is a bonus trigger that decrements the counter if 
-- an attendance record is deleted

-- PostgreSQL version:
CREATE OR REPLACE FUNCTION decrement_member_check_ins()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE member 
    SET total_check_ins = GREATEST(total_check_ins - 1, 0)
    WHERE id = OLD.member_id;
    RETURN OLD;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trigger_decrement_check_ins ON attendance;

CREATE TRIGGER trigger_decrement_check_ins
    AFTER DELETE ON attendance
    FOR EACH ROW
    EXECUTE FUNCTION decrement_member_check_ins();

-- SQLite version (uncomment if using SQLite):
/*
DROP TRIGGER IF EXISTS decrement_check_ins;

CREATE TRIGGER decrement_check_ins
    AFTER DELETE ON attendance
BEGIN
    UPDATE member 
    SET total_check_ins = MAX(total_check_ins - 1, 0)
    WHERE id = OLD.member_id;
END;
*/