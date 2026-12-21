from datetime import datetime, timedelta
import pytest

from parking_app import ParkingLot, is_valid_plate, occupancy_rate, parked_hours, parking_fee


class TestReq01ValidPlate:
    def test_positive_standard_plate_is_valid(self):
        # Arrange
        plate = "59A-12345"

        # Act
        result = is_valid_plate(plate)

        # Assert
        assert result is True

    @pytest.mark.parametrize(
        "plate",
        [
            "",
            "59A12345",
            "59a-12345",
            "5A-12345",
            "59AB-12345",
            "59A-1234",
            "59A-123456",
            "59A-1234A",
        ],
    )
    def test_negative_invalid_format_is_invalid(self, plate):
        # Arrange & Act
        result = is_valid_plate(plate)

        # Assert
        assert result is False

    @pytest.mark.parametrize("plate", ["00A-00000", "99Z-99999"])
    def test_edge_min_and_max_plate_are_valid(self, plate):
        # Arrange & Act
        result = is_valid_plate(plate)

        # Assert
        assert result is True


class TestReq02ParkedHours:
    @pytest.mark.parametrize(
        "minutes_elapsed, expected",
        [
            (0, 1),
            (30, 1),
            (61, 2),
            (150, 3),
        ],
    )
    def test_positive_parked_hours_calculation(self, minutes_elapsed, expected):
        # Arrange
        time_in = datetime(2026, 3, 1, 8, 0)
        time_out = time_in + timedelta(minutes=minutes_elapsed)

        # Act
        result = parked_hours(time_in, time_out)

        # Assert
        assert result == expected

    def test_negative_time_out_before_time_in_raises(self):
        # Arrange
        time_in = datetime(2026, 3, 1, 10, 0)
        time_out = datetime(2026, 3, 1, 9, 59)

        # Act & Assert
        with pytest.raises(ValueError, match="INVALID_TIME"):
            parked_hours(time_in, time_out)

    @pytest.mark.parametrize("minutes_elapsed, expected", [(0, 1), (59, 1), (60, 1)])
    def test_edge_minute_hour_boundaries(self, minutes_elapsed, expected):
        # Arrange
        time_in = datetime(2026, 3, 1, 8, 0)
        time_out = time_in + timedelta(minutes=minutes_elapsed)

        # Act
        result = parked_hours(time_in, time_out)

        # Assert
        assert result == expected


class TestReq03MotorbikeFee:
    @pytest.mark.parametrize(
        "hours, expected",
        [
            (2, 5_000),
            (4, 5_000),
            (6, 9_000),
        ],
    )
    def test_positive_motorbike_fee_by_tier(self, hours, expected):
        # Arrange & Act
        fee = parking_fee("MOTORBIKE", hours)

        # Assert
        assert fee == expected

    @pytest.mark.parametrize("hours", [0, -1])
    def test_negative_hours_less_than_one_raises(self, hours):
        # Arrange
        vehicle = "MOTORBIKE"

        # Act & Assert
        with pytest.raises(ValueError, match="INVALID_HOURS"):
            parking_fee(vehicle, hours)

    @pytest.mark.parametrize(
        "hours, expected",
        [
            (1, 5_000),
            (4, 5_000),
            (5, 7_000),
            (16, 29_000),
            (17, 30_000),
            (20, 30_000),
        ],
    )
    def test_edge_motorbike_base_hours_and_cap(self, hours, expected):
        # Arrange & Act
        fee = parking_fee("MOTORBIKE", hours)

        # Assert
        assert fee == expected


class TestReq04CarFee:
    @pytest.mark.parametrize(
        "hours, expected",
        [
            (1, 20_000),
            (2, 20_000),
            (4, 40_000),
            (10, 100_000),
        ],
    )
    def test_positive_car_fee_by_tier(self, hours, expected):
        # Arrange & Act
        fee = parking_fee("CAR", hours)

        # Assert
        assert fee == expected

    @pytest.mark.parametrize("vehicle", ["TRUCK", "BUS", "BICYCLE", "", "car"])
    def test_negative_invalid_vehicle_in_parking_fee_raises(self, vehicle):
        # Arrange
        hours = 2

        # Act & Assert
        with pytest.raises(ValueError, match="INVALID_VEHICLE"):
            parking_fee(vehicle, hours)

    @pytest.mark.parametrize("vehicle", ["TRUCK", "BUS", "", "car"])
    def test_negative_invalid_vehicle_in_check_in_raises(self, vehicle):
        # Arrange
        lot = ParkingLot(capacity=3)
        time_in = datetime(2026, 3, 1, 8, 0)

        # Act & Assert
        with pytest.raises(ValueError, match="INVALID_VEHICLE"):
            lot.check_in("59A-12345", vehicle, time_in)
        assert lot.occupied == 0
        assert "59A-12345" not in lot.inside

    @pytest.mark.parametrize(
        "hours, expected",
        [
            (1, 20_000),
            (2, 20_000),
            (3, 30_000),
            (19, 190_000),
            (20, 200_000),
            (25, 200_000),
        ],
    )
    def test_edge_car_base_hours_and_cap(self, hours, expected):
        # Arrange & Act
        fee = parking_fee("CAR", hours)

        # Assert
        assert fee == expected

class TestReq05OccupancyRate:
    @pytest.mark.parametrize(
        "occupied, capacity, expected",
        [
            (25, 100, 25.0),
            (1, 3, pytest.approx(33.3333, abs=1e-4)),
        ],
    )
    def test_positive_occupancy_rate(self, occupied, capacity, expected):
        # Arrange & Act
        result = occupancy_rate(occupied, capacity)

        # Assert
        assert result == expected

    @pytest.mark.parametrize("capacity", [0, -10])
    def test_negative_non_positive_capacity_raises(self, capacity):
        # Arrange & Act & Assert
        with pytest.raises(ValueError, match="INVALID_CAPACITY"):
            occupancy_rate(5, capacity)

    @pytest.mark.parametrize(
        "occupied, capacity, expected",
        [
            (0, 50, 0.0),
            (50, 50, 100.0),
            (60, 50, 120.0),
        ],
    )
    def test_edge_empty_full_and_over_capacity(self, occupied, capacity, expected):
        # Arrange & Act
        result = occupancy_rate(occupied, capacity)

        # Assert
        assert result == expected
