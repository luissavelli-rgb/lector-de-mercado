import pandas as pd, numpy as np, sys
for nombre, f in (("REAL","out/inv2_resultados.csv"),("AZAR","out_azar/inv2_resultados.csv")):
    t=pd.read_csv(f)
    sel=t[(t.win_ent>=56)&(t.n_ent>=60)]
    val=sel[(sel.win_pru>=55)&(sel.lb_pru>50)&(sel.n_pru>=30)]
    print(f"== {nombre}: reglas {len(t)}, corr(entreno,prueba)={t.win_ent.corr(t.win_pru):.3f}")
    print(f"   elegidas en entreno (>=56%): {len(sel)}, su acierto medio en prueba: {np.average(sel.win_pru, weights=sel.n_pru):.2f}%")
    print(f"   validadas: {len(val)}")
    for fam,g in t.groupby('familia'):
        s=g[(g.win_ent>=56)&(g.n_ent>=60)]
        v=s[(s.win_pru>=55)&(s.lb_pru>50)&(s.n_pru>=30)]
        mp = np.average(s.win_pru,weights=s.n_pru) if len(s) and s.n_pru.sum()>0 else float('nan')
        print(f"   {fam:10s} elegidas {len(s):4d}  prueba media {mp:5.1f}%  validadas {len(v)}")
