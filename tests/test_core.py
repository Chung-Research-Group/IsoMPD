import numpy as np
import pytest

from isompd import core


def test_nodes_round_trip():
    """An MPD whose ln K is linear between the nodes is recovered from its nodes."""
    n = 102                                              # the nodes then lie on integer N
    nodes = np.linspace(2.0, -6.0, 14) + 0.3 * np.sin(np.arange(14))
    lnpi = core.lnpi_from_lnk_nodes(nodes, n)
    assert np.isclose(np.logaddexp.reduce(lnpi), 0.0)
    assert np.allclose(core.lnk_nodes(lnpi), nodes)
    energy = core.energy_from_nodes(np.linspace(-3000.0, -2500.0, 14), n)
    assert energy[0] == 0.0
    assert np.allclose(core.energy_nodes(energy), np.linspace(-3000.0, -2500.0, 14))
    var = core.variance_from_nodes(np.linspace(1e4, 3e4, 14), n)
    assert np.allclose(core.variance_nodes(var), np.linspace(1e4, 3e4, 14))


def test_units_of_the_inputs():
    assert np.isclose(core.lnk0_from_henry(1e-5, 20.0), np.log(1e-5 * 1e4 * 20.0))
    assert list(core.n_max_from_n_sat([0.2, 3.0, 10.0, 107.88, 199.9])) == [4, 4, 11, 118, 219]


def test_henry_limit_and_pressure_reweighting():
    """At low pressure the uptake is K_H P, and reweighting in two steps equals one step."""
    cell_mass, henry = 15.0, 2.0e-5
    lnk0 = core.lnk0_from_henry(henry, cell_mass)
    mpd = core.langmuir_mpd("CO2", lnk0, 80, -2500.0, cell_mass)
    p = 1e-7                                              # bar
    assert np.isclose(mpd.uptake(core.T0, p), henry * p * 1e5, rtol=1e-4)
    assert np.isclose(mpd.henry(), henry)
    lnpi_5bar = mpd.reweight(core.T0, 5.0)[0]
    shifted = core.MPD("CO2", lnpi_5bar, mpd.energy, cell_mass)   # treat as if stored at P0: one more factor of 5/P0... checked through loadings
    q1 = mpd.loading(core.T0, [5.0, 20.0])
    assert np.isclose(q1[0], (np.exp(lnpi_5bar) * mpd.N).sum())
    # the MPD at 20 bar from the MPD at 5 bar: multiply Pi(N) by 4^N
    z = lnpi_5bar + mpd.N * np.log(4.0)
    z -= np.logaddexp.reduce(z)
    assert np.isclose(q1[1], (np.exp(z) * mpd.N).sum())
    assert shifted.n_max == mpd.n_max


def test_langmuir_isotherm_and_temperature():
    """The lattice MPD with an integer number of sites gives the Langmuir isotherm; a constant energy
    per molecule gives the van 't Hoff temperature dependence of K."""
    ns, k0, u = 50, 3.0, -2000.0
    N = np.arange(ns)
    lnpi = np.r_[0.0, np.cumsum(np.log(k0) + np.log(1.0 - N / ns) - np.log(N + 1.0))]
    mpd = core.MPD("CO2", lnpi, np.arange(ns + 1) * u, 10.0)
    for T in (278.0, 298.0, 318.0):
        for P in (0.01, 0.1, 1.0, 10.0):
            b = (k0 / ns) * (P / core.P0) * (core.T0 / T) * np.exp(-u * (1.0 / T - 1.0 / core.T0))
            assert np.isclose(mpd.loading(T, P), ns * b / (1.0 + b), rtol=1e-10)


def test_second_order_and_edge():
    mpd = core.langmuir_mpd("N2", 1.0, 30, -1500.0, 10.0)
    with pytest.raises(ValueError):
        mpd.uptake(350.0, 1.0, order=2)
    mpd.variance = np.arange(31) * 2.0e4
    assert mpd.uptake(350.0, 1.0, order=2) > mpd.uptake(350.0, 1.0, order=1)
    # an MPD whose K stays finite up to the largest macrostate fills up at high pressure
    mpd = core.MPD("N2", core.lnpi_from_lnk_nodes(np.linspace(2.0, -4.0, 14), 31), np.arange(31) * -1500.0, 10.0)
    assert mpd.edge_probability(298.0, 1e-3) < 1e-20
    assert mpd.edge_probability(250.0, 1000.0) > 0.01
    assert 0.0 < mpd.pressure_limit(250.0) < 1000.0
    assert np.isclose(core.rmsre([1.1, 2.2], [1.0, 2.0]), 10.0)
