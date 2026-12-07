from hang_cho import RideQueue


def test_empty_queue():
    q = RideQueue()
    assert q.size() == 0
    assert q.serve() is None
    assert q.position("YC01") is None
    assert q.cancel("YC01") is False


def test_fifo_order_and_positions():
    q = RideQueue()
    for code in ("YC01", "YC02", "YC03", "YC04"):
        q.join(code)

    assert q.size() == 4
    assert q.position("YC01") == 1
    assert q.position("YC04") == 4
    assert q.position("YC09") is None

    assert q.serve() == "YC01"
    assert q.serve() == "YC02"
    assert q.position("YC03") == 1
    assert q.position("YC04") == 2


def test_cancel_head_tail_and_missing():
    q = RideQueue()
    for code in ("YC01", "YC02", "YC03"):
        q.join(code)

    
    assert q.cancel("YC01") is True
    assert q.position("YC01") is None
    assert q.position("YC02") == 1

   
    assert q.cancel("YC03") is True
    assert q.size() == 1

   
    assert q.cancel("YC03") is False
    assert q.cancel("YC99") is False


def test_full_scenario():
    q = RideQueue()
    for code in ("YC01", "YC02", "YC03", "YC04"):
        q.join(code)

    assert (q.serve(), q.serve()) == ("YC01", "YC02")
    assert q.position("YC04") == 2
    assert q.position("YC09") is None
    assert q.cancel("YC03") is True
    assert q.cancel("YC09") is False
    assert q.serve() == "YC04"
    assert q.serve() is None
    assert q.size() == 0