

var picosim = {
    PicoSim: class {

        _robots = [];

        constructor(id) {

        };

        async get_version() {
            const response = await fetch('/api/version.json');
            return await response.json();
        };

        async get_robot_num() {
            const url = "/api/robot_num";
            const response = await fetch(url);
            return await response.json();
        };

        async setup() {
            console.log('this', this);
            const robot_num = await this.get_robot_num();
            this._robots = [];
            for(let i = 0;i < robot_num;++i) {
                this._robots.push(new picosim.PicoSimRobot(i));
            }
        };

        robots() {
            return this._robots.concat(); // return copy.
        };
    },

    GPSPoint: class {
        constructor(longitude, latitude, azimuth) {
            this.longitude = longitude;
            this.latitude = latitude;
            this.azimuth = azimuth;
        }
    },

    Waypoint: class {
        constructor(point) {
            this.point = point
            this.mode = 'MODE_NORMAL'
        }
    },

    Path: class {
        constructor(waypoints) {
            this.waypoints = waypoints
        }
    },

    PicoSimRobot: class  {
        _baseApiUrl = "";
        _id = -1;
        _info = null;
        constructor(id) {
            this._id = id;
            this._baseApiUrl = 'http://' + window.location.host + '/api/robot/';
        };

        async get_origin () {
            const response = await fetch(this._baseApiUrl + '/api/origin');
            return await response.json();
        };

        async fetch_info() {
            return await this.get_info();
        };

        // for backward compatibility.
        async get_info() {
            try {
                const response = await fetch(this._baseApiUrl + 'info.json?robot_index='+ this._id);
                this._info = await response.json();
                return this._info;
            } catch (e) {
                console.error('PicoSimRobot(' + this._id + ').get_info() failed. Exception is ', e);
                return null;
            }
        };

        info () {
            return JSON.parse(JSON.stringify(this._info)); // deepcopy
        };

        async set_target_velocity(vx, vy, wz) {
            return await fetch(this._baseApiUrl + 'target_velocity.json?robot_index=' + this._id,
                {method: 'PUT',
                    mode: 'cors',
                    headers: {'Content-Type': 'application/json' },
                    body: JSON.stringify({'x': vx, 'y': vy,'theta': wz})
                });
        };

        async get_path() {
            const response = await fetch(this._baseApiUrl + 'path.json?robot_index=' + this._id);
            return await response.json();
        }

        async set_path(path) {
            return await fetch(this._baseApiUrl + 'path.json?robot_index=' + this._id,
                {method: 'PUT',
                    mode: 'cors',
                    headers: {'Content-Type': 'application/json' },
                    body: JSON.stringify(path)
                });
        }

    },
};


