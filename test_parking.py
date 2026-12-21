"""Unit test cho PHẦN B (REQ-06 đến REQ-12): lớp ParkingLot có state."""
from datetime import datetime, timedelta

import pytest

from parking_app import DEBT_LIMIT, LOST_TICKET, ParkingLot

TIME_IN = datetime(2026, 3, 1, 8, 0)
PLATE_1 = "59A-12345"
PLATE_2 = "59B-67890"


class ParkingLotCase:
    """Setup/Teardown dùng chung: mỗi test nhận một bãi giữ xe MỚI."""

    def setup_method(self):
        self.lot = ParkingLot(capacity=3)

    def teardown_method(self):
        self.lot.inside.clear()
        self.lot.debts.clear()
        self.lot.blacklist.clear()


class TestReq06CanEnter(ParkingLotCase):
    def test_positive_valid_clean_plate_can_enter(self):
        # Arrange
        plate = PLATE_1

        # Act
        allowed = self.lot.can_enter(plate)

        # Assert
        assert allowed is True

    def test_negative_invalid_plate_cannot_enter(self):
        # Arrange
        plate = "INVALID"

        # Act
        allowed = self.lot.can_enter(plate)

        # Assert
        assert allowed is False

    def test_negative_blacklisted_plate_cannot_enter(self):
        # Arrange
        self.lot.blacklist.add(PLATE_1)

        # Act & Assert
        assert self.lot.can_enter(PLATE_1) is False
        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in(PLATE_1, "MOTORBIKE", TIME_IN)

    def test_negative_invalid_vehicle_on_check_in_raises(self):
        # Arrange & Act & Assert (bổ sung cho REQ-04: cả khi check-in)
        with pytest.raises(ValueError, match="INVALID_VEHICLE"):
            self.lot.check_in(PLATE_1, "TRUCK", TIME_IN)
        assert self.lot.occupied == 0

    @pytest.mark.parametrize(
        "debt, expected",
        [
            (DEBT_LIMIT - 1, True),
            (DEBT_LIMIT, False),      # Sẽ FAIL với code hiện tại (dùng <= thay vì <)
            (DEBT_LIMIT + 1, False),
        ],
    )
    def test_edge_debt_around_100000(self, debt, expected):
        # Arrange
        self.lot.debts[PLATE_1] = debt

        # Act
        allowed = self.lot.can_enter(PLATE_1)

        # Assert
        assert allowed is expected


class TestReq07CheckInSuccess(ParkingLotCase):
    def test_positive_check_in_records_vehicle_and_increments_occupied(self):
        # Arrange & Act
        self.lot.check_in(PLATE_1, "MOTORBIKE", TIME_IN)

        # Assert
        assert self.lot.occupied == 1
        assert self.lot.inside[PLATE_1] == ("MOTORBIKE", TIME_IN)

    def test_edge_last_available_slot_can_check_in(self):
        # Arrange
        self.lot.check_in("59A-11111", "MOTORBIKE", TIME_IN)
        self.lot.check_in("59A-22222", "CAR", TIME_IN)

        # Act
        self.lot.check_in("59A-33333", "MOTORBIKE", TIME_IN)

        # Assert
        assert self.lot.occupied == 3
        assert len(self.lot.inside) == 3


class TestReq08LotFull(ParkingLotCase):
    def test_negative_full_lot_raises_and_keeps_state(self):
        # Arrange
        lot = ParkingLot(capacity=1)
        lot.check_in(PLATE_1, "MOTORBIKE", TIME_IN)

        # Act & Assert
        with pytest.raises(ValueError, match="LOT_FULL"):
            lot.check_in(PLATE_2, "CAR", TIME_IN)
        assert lot.occupied == 1
        assert PLATE_1 in lot.inside
        assert PLATE_2 not in lot.inside


class TestReq09AlreadyInside(ParkingLotCase):
    def test_negative_duplicate_check_in_raises_and_keeps_occupied(self):
        # Arrange
        self.lot.check_in(PLATE_1, "MOTORBIKE", TIME_IN)

        # Act & Assert
        with pytest.raises(ValueError, match="ALREADY_INSIDE"):
            self.lot.check_in(PLATE_1, "MOTORBIKE", TIME_IN + timedelta(minutes=10))
        assert self.lot.occupied == 1  # Sẽ FAIL với code hiện tại (bị tăng lên 2)


class TestReq10CheckOutSuccess(ParkingLotCase):
    def setup_method(self):
        super().setup_method()
        self.lot.check_in(PLATE_1, "MOTORBIKE", TIME_IN)

    def test_positive_check_out_returns_fee_and_updates_state(self):
        # Arrange
        time_out = TIME_IN + timedelta(hours=2)  # 2 giờ -> 5_000đ

        # Act
        fee = self.lot.check_out(PLATE_1, time_out)

        # Assert
        assert fee == 5_000
        assert self.lot.occupied == 0
        assert PLATE_1 not in self.lot.inside
        assert self.lot.revenue == 5_000

    def test_positive_revenue_accumulates_across_checkouts(self):
        # Arrange
        self.lot.check_in(PLATE_2, "CAR", TIME_IN)
        time_out = TIME_IN + timedelta(hours=1)

        # Act
        fee1 = self.lot.check_out(PLATE_1, time_out)
        fee2 = self.lot.check_out(PLATE_2, time_out)

        # Assert
        assert fee1 == 5_000
        assert fee2 == 20_000
        assert self.lot.revenue == 25_000
        assert self.lot.occupied == 0


class TestReq11CheckOutNotInside(ParkingLotCase):
    def test_negative_check_out_unknown_plate_raises(self):
        # Arrange
        time_out = TIME_IN + timedelta(hours=1)

        # Act & Assert
        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out(PLATE_1, time_out)

    def test_negative_second_check_out_raises(self):
        # Arrange
        self.lot.check_in(PLATE_1, "MOTORBIKE", TIME_IN)
        time_out = TIME_IN + timedelta(hours=1)
        self.lot.check_out(PLATE_1, time_out)

        # Act & Assert
        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out(PLATE_1, time_out + timedelta(minutes=15))


class TestReq12LostTicket(ParkingLotCase):
    def setup_method(self):
        super().setup_method()
        self.lot.check_in(PLATE_1, "MOTORBIKE", TIME_IN)

    def test_positive_lost_ticket_adds_surcharge_to_fee_and_revenue(self):
        # Arrange
        time_out = TIME_IN + timedelta(minutes=30)  # 1 giờ -> 5_000đ + 50_000đ

        # Act
        fee = self.lot.check_out(PLATE_1, time_out, lost_ticket=True)

        # Assert
        expected = 5_000 + LOST_TICKET
        assert fee == expected
        assert self.lot.revenue == expected  # Sẽ FAIL với code hiện tại (chỉ là 5_000)
