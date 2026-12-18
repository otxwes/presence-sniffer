import asyncio

from pythonosc.udp_client import SimpleUDPClient

from presence.control import SensitivityControl


def test_control_server_forwards_clamped_sensitivity():
    async def scenario():
        received = []
        ctrl = SensitivityControl(received.append, host="127.0.0.1", port=0)
        port = await ctrl.start()
        client = SimpleUDPClient("127.0.0.1", port)
        client.send_message("/sensitivity", 2.5)
        await asyncio.sleep(0.05)
        client.send_message("/sensitivity", 99.0)
        await asyncio.sleep(0.05)
        client.send_message("/sensitivity", 0.01)
        await asyncio.sleep(0.05)
        ctrl.stop()
        return received

    assert asyncio.run(scenario()) == [2.5, 4.0, 0.25]


def test_control_server_ignores_invalid_or_missing_values():
    async def scenario():
        received = []
        ctrl = SensitivityControl(received.append, host="127.0.0.1", port=0)
        port = await ctrl.start()
        client = SimpleUDPClient("127.0.0.1", port)
        client.send_message("/sensitivity", "bad")
        await asyncio.sleep(0.05)
        client.send_message("/sensitivity", float("nan"))
        await asyncio.sleep(0.05)
        client.send_message("/sensitivity", [])
        await asyncio.sleep(0.05)
        client.send_message("/other", 1.0)
        await asyncio.sleep(0.05)
        ctrl.stop()
        return received

    assert asyncio.run(scenario()) == []
