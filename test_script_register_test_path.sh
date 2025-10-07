#!/bin/sh
curl -X 'PUT' \
  'http://localhost:8080/api/robot/path.json?robot_index=0' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "waypoints": [
    {
      "point": {
        "longitude": 135.0013,
        "latitude":34.6497,
        "azimuth": 0
      }
    },
    {
      "point": {
        "longitude": 135.0014,
        "latitude":34.6497,
        "azimuth": 0
      }
    },
    {
      "point": {
        "longitude": 135.0014,
        "latitude":34.6498,
        "azimuth": 0
      }
    },
    {
      "point": {
        "longitude": 135.0013,
        "latitude":34.6498,
        "azimuth": 0
      }
    }
  ]
}'