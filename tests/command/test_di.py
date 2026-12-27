# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

import typing as t
import xuanqiao
import pytest
from xuanqiao import command as cmd

bot = xuanqiao.GatewayBot("MzA4MjkzNjAzNTMxMjkyNjcy.DN9r_A.amogus", banner=None)
client = cmd.GatewayClient(bot)


class Dummy:
    def __init__(self, val: int):
        self.val = val


client.set_type_dependency(Dummy, Dummy(0))


@client.inject_dependencies
def dummy_callback(dummy: Dummy = cmd.inject()) -> int:
    dummy.val += 1
    return dummy.val


@client.inject_dependencies
async def async_dummy_callback(dummy: Dummy = cmd.inject()) -> int:
    dummy.val += 1
    return dummy.val


@client.inject_dependencies
def injects_client(client: xuanqiao.command.abc.Client[t.Any] = cmd.inject()) -> xuanqiao.command.abc.Client[t.Any]:
    return client


@client.inject_dependencies
def injects_client_improperly_typed(client: xuanqiao.command.abc.Client = cmd.inject()) -> xuanqiao.command.abc.Client:
    return client


@client.inject_dependencies
def injects_exact_client(client: cmd.GatewayClient = cmd.inject()) -> cmd.GatewayClient:
    return client


injector = cmd.Injector()
injector.set_type_dependency(Dummy, Dummy(0))
manually_injected_client = cmd.GatewayClient(bot, injector=injector)


@manually_injected_client.inject_dependencies
def manual_dummy_callback(dummy: Dummy = cmd.inject()) -> int:
    dummy.val += 1
    return dummy.val


@pytest.mark.asyncio
async def test_inject() -> None:
    assert dummy_callback() == 1
    assert await async_dummy_callback() == 2
    assert dummy_callback() == 3
    assert injects_client() is client
    assert injects_client_improperly_typed() is client
    assert injects_exact_client() is client
    assert manual_dummy_callback() == 1
