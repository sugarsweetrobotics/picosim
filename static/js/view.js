
function Waypoint(lat, lon, azimuth, mode) {
	if (azimuth === undefined) {
		azimuth = 0;
	}
	if (mode === undefined) {
		mode = 'normal'
	}
	return {
		mode: mode,
		gps: {
			azimuth: azimuth,
			latitude: lat,
			longitude: lon
		},
		pose: [0, 0, 0]
	};
}

var V = {

	direction_markers: [],
	history_markers: [],

    mouse_mode: {
		target_index: -1,
		mode: 'normal',
    },
	pathMarkers: [],
	paths: [],
	readOnlyProps: [false, false],
	originMarker: {},
	map: {},
	robotMarkers: [],
	otherRobotMarker: undefined,

	addOtherRobotMarker: function() {

	},

	plotMarker: function (marker_name, color_name, pose, path_index, marker_index, mode) {
		const iconAnchor = [12, 41];
		let icon = new L.Icon({
			iconUrl: 'static/js/icons/marker-icon-2x-'+ color_name + '.png',
			shadowUrl: 'static/js/icons/marker-shadow.png',
			iconSize: [25, 41],
			iconAnchor: iconAnchor,
			popupAnchor: [1, -34],
			shadowSize: [41, 41]
		});
		let directionIcon = null;

		let popup = L.popup().setContent(marker_name);
		let m = L.marker(new L.LatLng(pose.latitude, pose.longitude),
				 {title: marker_name,
				  icon: icon,
				  rotationAngle: 0});
				  //m.options.draggable = true;

		return m.bindPopup(popup).addTo(this.map);
	},

	pathToMarkers: function (path, path_index) {
		// console.log('pathToMarkers(', path, path_index, ') called');
		let lines = [];
		let tmp = null;
		let markers = [];
		if (path !== null && path !== undefined) {
			markers = path.waypoints.map((wp, i) => {
				const title = 'waypointr_' + i  + '(' + wp.mode + ')';
				let marker_color = path_index == 0 ? 'red': ( path_index == 1 ? 'green' : 'blue');
				if (tmp === null) {
					tmp = new L.LatLng(wp.point.latitude, wp.point.longitude);
				} else {
					const cur = new L.LatLng(wp.point.latitude, wp.point.longitude);
					lines.push([tmp, cur]);
					tmp = cur;
				}
				return this.plotMarker(title, marker_color, wp.point, path_index, i, wp.mode, 0.0);
			});
		}
		let marker_color = path_index == 0 ? 'red':'green';
		let pline = L.polyline(lines, { color: marker_color, weight: 5, bubblingMouseEvents: false }).addTo(this.map);
		plines[path_index] = pline;
		// console.log('pathToMarkers() exit with ', markers);
		return markers;
	},

	setOrigin: function(originInfo) {
		this.originMarker = this.plotMarker("原点", "black", originInfo.gps);
	},

	updateRobotMarkerPosition: async function () {
		// console.log('updateRobotMarkerPosition() called');
		const robots = simulator.robots();
		let infos = await Promise.all(robots.map(async (robot)=>{return await robot.get_info();}));
		infos.map((info, i)=>{
			// console.log(' - robot: ', info);
			if (this.robotMarkers[i] !== undefined) {
			    this.robotMarkers[i].setLatLng(new L.LatLng(info.current_pose_gps.latitude, info.current_pose_gps.longitude));
				this.robotMarkers[i].setRotationAngle(info.current_pose_gps.azimuth);
			}
		});
	},


    clearPaths: function(index) {
		this.paths = [];
    },

	setPath: function(index, path) {
		this.paths[index] = path;
	},

    setPaths: function(paths) {
		this.paths = paths;
    },

	setPathMarkers: function(markers) {
		this.pathMarkers = markers;
	},

	waypoints_stack_: [],

	updatePathMarkerPosition: async function(index, path) {
		// console.log('udpatePathMarkerPosition(', index, ')');
		if (simulator === null) return;
		const robots = simulator.robots();
		if (index === undefined) return this.updatePathMarkerPositionAll();
		if (path === undefined) {
			path = await robots[index].get_path();
		}
		this.setPath(index, path);
		this.updatePathMarker(index);
	},

	updatePathMarkerPositionAll: async function () {
		const robots = simulator.robots()
		this.setPaths(await Promise.all(robots.map(async (r, i)=> {
			this.updatePathMarkerPosition(i);
		})));
	},

	updatePathMarker: function() {
		this.pathMarkers.forEach((pathMarker, i) => {
			pathMarker.forEach((m) => {
				this.map.removeLayer(m);
				m.remove();
			});
			pathMarker.splice(0);
		});
		this.direction_markers.forEach((dm, i) => {
			this.map.removeLayer(dm);
			dm.remove();
		});
		plines.forEach((pline) => {
			this.map.removeLayer(pline);
		});
		this.setPathMarkers(this.paths.map((path, i)=>{return this.pathToMarkers(path, i);}));
	},

    updateMessage: async function(idName) {
		let elem = document.getElementById(idName);
		elem.innerHTML += await getDebugMessage();
    },
};

function degrees(radian) {
	return (radian) / Math.PI * 180.0;
}