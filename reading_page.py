"""Reading page of this model. Run: python reading_page.py"""
from model import Scenario, solve
from page import bars, build, line


def run(desal=1.5, tank=1.0):
    return solve(Scenario((4, 8, 2, 6), (1, 1, 1, 1), 5, 20, .01, desal, 5, tank))


def study():
    r = run(); q = r['periods']; hours = [f'Hour {k}' for k in range(1, 5)]
    d, tanks = [round(.1*k, 1) for k in range(2, 17)], [round(.1*k, 1) for k in range(0, 9)]
    val = [[run(a, b)['hydrogen_kg'] for b in tanks] for a in d]
    dry, wet = run(.8, 0)['hydrogen_kg'], run(.8, 1)['hydrogen_kg']; lost = sum(p['curtailment_mw'] for p in q)
    return dict(repo='offshore-wind-hydrogen-water', thanks='Thank you to the author. I took only the topic from this thesis. The model, the numbers and the text here are my own.',
      refs=[('Alejandro Aranda Marquez', 'Requirements Evaluation for the Implementation of Offshore Electrolysers in Green Hydrogen Production: An Approach for the Marine Industry', 'Master&#39;s thesis, Université de Liège and Universidad Politécnica de Madrid, 2025', 'https://matheo.uliege.be/handle/2268.2/25049')],
      title='Can an offshore wind plant make hydrogen and its own water?',
      lead='An electrolyzer at sea needs power and pure water. The water has to be made from seawater first, and that takes power too. My model decides hour by hour how to share the wind.',
      guess=('which needs more of the wind power: the electrolyzer or the desalination?', f'The electrolyzer. In the first hour it takes {q[0]["electrolyzer_mw"]:.3f} of the 4 MW. Desalination needs very little, but without water nothing runs.'),
      chapters=[dict(h=f'Four hours of wind make {r["hydrogen_kg"]:.0f} kg of hydrogen', t=f'The electrolyzer can use 5 MW at most. In the windy hours 2 and 4 a total of {lost:.1f} MWh stays unused, because the electrolyzer is already full.', x='', y='MW', yr=[0, 9.5], bar=1, dec=1, traces=[bars('Wind', hours, [p['wind_mw'] for p in q]), bars('Electrolyzer', hours, [p['electrolyzer_mw'] for p in q]), bars('Unused wind', hours, [p['curtailment_mw'] for p in q])]),
                dict(h='Water is made when wind is plentiful', t='In hour 2 the plant makes more water than it needs and stores the rest. In the weak hour 3 desalination stops, and the electrolyzer uses the stored water. The solver found this plan, but other plans can give the same amount of hydrogen.', x='', y='m³', yr=[0, 1.8], bar=1, dec=1, traces=[bars('Water made', hours, [p['desalination_m3_per_h'] for p in q]), bars('In the tank at the end', hours, [p['water_end_m3'] for p in q])]),
                dict(h='A tank helps when desalination is small', t=f'With a desalination unit of 0.8 m³/h the plant makes {dry:.0f} kg without a tank and {wet:.0f} kg with a 1 m³ tank. With a large unit the tank hardly matters.', x='Desalination capacity, m³/h', y='Hydrogen in four hours, kg', xr=[.15, 1.65], yr=[0, 350], traces=[line('With a 1 m³ tank', d, [run(a, 1)['hydrogen_kg'] for a in d]), line('Without a tank', d, [run(a, 0)['hydrogen_kg'] for a in d], 'dash')])],
      tool=dict(t='Choose the size of the desalination unit and the water tank. The optimizer finds the best plan for every combination.', x='Desalination capacity, m³/h', y='Hydrogen, kg', yr=[0, 350], xr=[.15, 1.65], s=[dict(name='Desalination capacity', unit='m³/h', v=d, start=6), dict(name='Water tank', unit='m³', v=tanks, start=0)],
                val=[[round(v, 3) for v in a] for a in val], text=[[f'{v:.0f} kg of hydrogen in four hours' for v in a] for a in val]),
      inputs=[('Wind power', '4, 8, 2 and 6 MW, one hour each', 'own assumption'), ('Electrolyzer', '5 MW, 20 kg of hydrogen per MWh', 'own assumption'), ('Water for hydrogen', '0.01 m³ per kg', 'own assumption'), ('Desalination', '1.5 m³/h, 5 kWh per m³', 'own assumption'), ('Water tank', '1 m³, empty at the start', 'own assumption')],
      limits='Only four hours are modelled. Costs, start-up, minimum load, brine disposal, hydrogen compression and storage are missing.')


if __name__ == '__main__':
    build(study())
