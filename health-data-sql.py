!apt install postgresql postgresql-contrib &>log
!service postgresql start
!sudo -u postgres psql -c "CREATE USER root WITH SUPERUSER"

import requests
import pandas as pd
import json

url = 'https://chronicdata.cdc.gov/resource/swc5-untb.json'

response = requests.get(url).json()

data = pd.DataFrame(response)
print(data.columns)
metadata = {'Url': url}

data.to_csv('health_data.csv', index=False)

with open('health_data_metadata.json', 'w') as f:
  json.dump(metadata, f, indent=4)

import pandas as pd

health = pd.read_csv('health_data.csv')

states = health[['stateabbr', 'statedesc']].drop_duplicates().reset_index(drop=True).reset_index().rename(columns = {'index': 'id'})

health['state_id'] = health[['stateabbr', 'statedesc']].merge(states, how='left', on='stateabbr')['id']
health.drop(columns = ['stateabbr', 'statedesc'], inplace=True)

health.head(5)

health['category'].unique()

states.head(5)

from sqlalchemy import create_engine

engine = create_engine('postgresql+psycopg2://@/postgres')

health.to_sql('health', engine, if_exists='replace', index=True)
states.to_sql('states', engine, if_exists='replace', index=False)

#%sql DROP TABLE states, health;

# Commented out IPython magic to ensure Python compatibility.
# %sql SELECT * FROM health LIMIT 5;

# Commented out IPython magic to ensure Python compatibility.
# %sql SELECT * FROM states LIMIT 5;

# Commented out IPython magic to ensure Python compatibility.
# %%sql
# SELECT s.statedesc, h.data_value
# FROM health h, states s
# WHERE h.data_value > 30 AND h.measureid = 'OBESITY' AND h.state_id = s.id
# ORDER BY data_value DESC
# LIMIT 10;

# Commented out IPython magic to ensure Python compatibility.
# %%sql
# SELECT s.statedesc, h.data_value, 100 * h.totalpop18plus / h.totalpopulation AS adult_perc
# FROM health h, states s
# WHERE h.data_value > 20 AND h.measureid = 'DEPRESSION' AND h.state_id = s.id
# ORDER BY data_value DESC
# LIMIT 10;

# Commented out IPython magic to ensure Python compatibility.
# %%sql
# CREATE OR REPLACE PROCEDURE UpdateHealthData(
#     h_index INTEGER,
#     new_data_value NUMERIC,
#     new_low_confidence_limit NUMERIC,
#     new_high_confidence_limit NUMERIC
# )
# AS
# $$
# BEGIN
#     UPDATE health
#     SET data_value = new_data_value,
#         low_confidence_limit = new_low_confidence_limit,
#         high_confidence_limit = new_high_confidence_limit
#     WHERE index = h_index;
# END;
# $$ LANGUAGE plpgsql;

# Commented out IPython magic to ensure Python compatibility.
# %%sql
# SELECT index, data_value,	low_confidence_limit, high_confidence_limit FROM health WHERE index = 0;

# Commented out IPython magic to ensure Python compatibility.
# %sql CALL UpdateHealthData(0, 11.9, 11.7, 12.3)

# Commented out IPython magic to ensure Python compatibility.
# %%sql
# SELECT index, data_value,	low_confidence_limit, high_confidence_limit FROM health WHERE index = 0;

# Commented out IPython magic to ensure Python compatibility.
# %%sql
# CREATE OR REPLACE PROCEDURE DeleteHealthDataByCategory(
#     p_category VARCHAR(255)
# )
# AS
# $$
# BEGIN
#     DELETE FROM health
#     WHERE category = p_category;
# END;
# $$ LANGUAGE plpgsql;

# Commented out IPython magic to ensure Python compatibility.
# %sql SELECT * FROM health WHERE category = 'Health-Related Social Needs';

# Commented out IPython magic to ensure Python compatibility.
# %sql CALL DeleteHealthDataByCategory('Health-Related Social Needs')

# Commented out IPython magic to ensure Python compatibility.
# %sql SELECT * FROM health WHERE category = 'Health-Related Social Needs';

# Commented out IPython magic to ensure Python compatibility.
# %%sql
# CREATE OR REPLACE FUNCTION GetAverageDataValue(
#     p_category VARCHAR(255)
# )
# RETURNS DOUBLE PRECISION AS
# $$
# DECLARE
#     avg_data_value DOUBLE PRECISION;
# BEGIN
#     SELECT AVG(data_value) INTO avg_data_value
#     FROM health
#     WHERE category = p_category;
#     RETURN avg_data_value;
# END;
# $$ LANGUAGE plpgsql;

# Commented out IPython magic to ensure Python compatibility.
# %%sql
# SELECT GetAverageDataValue('Disability');

# Commented out IPython magic to ensure Python compatibility.
# %%sql
# CREATE OR REPLACE FUNCTION GetStateNameByAbbreviation(
#     p_stateabbr VARCHAR(2)
# )
# RETURNS VARCHAR(255) AS
# $$
# DECLARE
#     state_name VARCHAR(255);
# BEGIN
#     SELECT statedesc INTO state_name
#     FROM states
#     WHERE stateabbr = p_stateabbr;
#     RETURN state_name;
# END;
# $$ LANGUAGE plpgsql;

# Commented out IPython magic to ensure Python compatibility.
# %%sql
# SELECT GetStateNameByAbbreviation('AK');

# Commented out IPython magic to ensure Python compatibility.
# %%sql
# CREATE OR REPLACE FUNCTION GetTotalHealthDataByState(
#     p_stateabbr VARCHAR(2)
# )
# RETURNS INTEGER AS
# $$
# DECLARE
#     total_data INTEGER;
# BEGIN
#     SELECT COUNT(*) INTO total_data
#     FROM health h
#     JOIN states s ON h.state_id = s.id
#     WHERE s.stateabbr = p_stateabbr;
#     RETURN total_data;
# END;
# $$ LANGUAGE plpgsql;

# Commented out IPython magic to ensure Python compatibility.
# %%sql
# SELECT GetTotalHealthDataByState('AK');