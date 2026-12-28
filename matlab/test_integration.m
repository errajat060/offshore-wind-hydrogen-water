run_example;
expected = 20 * (4 / (1 + 0.005 * 20 * 0.01) + 5 + 2 + 5);
assert(abs(output.hydrogen_kg - expected) < 1e-7);
inventory = scenario.initial_water_m3;
total = 0;
for t = 1:numel(output.periods)
    row = output.periods(t);
    assert(abs(row.wind_mw - row.electrolyzer_mw - ...
        row.desalination_m3_per_h * scenario.desalination_kwh_per_m3 / 1000 ...
        - row.curtailment_mw) < 1e-7);
    assert(row.electrolyzer_mw >= -1e-7 && row.electrolyzer_mw <= scenario.electrolyzer_mw + 1e-7);
    assert(row.desalination_m3_per_h >= -1e-7 && row.desalination_m3_per_h <= scenario.desalination_m3_per_h + 1e-7);
    assert(row.curtailment_mw >= -1e-7);
    assert(abs(row.hydrogen_kg - row.electrolyzer_mw * row.duration_h * ...
        scenario.hydrogen_kg_per_mwh) < 1e-7);
    inventory = inventory + row.desalination_m3_per_h * row.duration_h ...
        - row.hydrogen_kg * scenario.water_m3_per_kg;
    assert(abs(inventory - row.water_end_m3) < 1e-7);
    assert(inventory >= -1e-7 && inventory <= scenario.tank_m3 + 1e-7);
    total = total + row.hydrogen_kg;
end
assert(abs(inventory - scenario.initial_water_m3) < 1e-7);
assert(abs(total - output.hydrogen_kg) < 1e-7);
shift = struct('wind_mw', [3 1], 'duration_h', [1 1], ...
    'electrolyzer_mw', 1, 'hydrogen_kg_per_mwh', 1, ...
    'water_m3_per_kg', 1, 'desalination_m3_per_h', 2, ...
    'desalination_kwh_per_m3', 1000, 'tank_m3', 1, 'initial_water_m3', 0);
with_storage = solve_dispatch(shift);
shift.tank_m3 = 0;
without_storage = solve_dispatch(shift);
assert(abs(with_storage.hydrogen_kg - 2) < 1e-7);
assert(abs(without_storage.hydrogen_kg - 1.5) < 1e-7);
invalid = scenario;
invalid.wind_mw(1) = -1;
rejected = false;
try
    solve_dispatch(invalid);
catch err
    if contains(err.message, 'wind must contain finite nonnegative values')
        rejected = true;
    else
        rethrow(err);
    end
end
assert(rejected, 'Negative wind input should be rejected by the Python model.');
fprintf('MATLAB-Python integration checks passed.\n');
