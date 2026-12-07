"""Current comparison plus an explicit archived-14 reference view on port 8503."""
from pathlib import Path
import runpy
import streamlit as st

if st.query_params.get('view') == 'legacy14':
    st.warning('ARCHIVED 14-STRATEGY VIEW · Original DM/WML research evidence. The current 15-strategy choice is on the updated page.')
    st.link_button('Return to current 15-strategy comparison','?view=current')
    source=Path(__file__).resolve().parents[1]/'provenance/selection15_20261206/before_14/app/dashboard.py'
    if source.is_file() and (source.parent/'data/ledger.parquet').is_file():
        runpy.run_path(str(source),run_name='__main__')
    else:
        st.info('The archived local presentation bundle is optional and is not included in source-only checkouts. Use the current comparison or inspect the original source commit below.')
        st.link_button('Original 14-strategy source', 'https://github.com/MCWang721/ieor4511-momentum-strategies/tree/c74e87e4324c967ed92968345a3df980d9d1fecd')
else:
    from dashboard15 import main
    main()
