

function UDNav(id) {
	let baseApiUrl = 'http://' + window.location.host + '/api/ud_nav/';
	if( id !== undefined) {
		baseApiUrl = baseApiUrl + id + '/'
	}
	// console.log('base :', baseApiUrl);
	return {

		get_info: async function () {
			let info = await fetch(baseApiUrl + 'info');
			return info.json();
		},

		reload_param: async function() {
			const result = await fetch(baseApiUrl + 'reload',
			{
				method: 'PUT',
				mode: 'cors',
				headers: {'Content-Type': 'application/json'},
				body: JSON.stringify({})
			});
			return await result.json()
		},

		save_param: async function() {
			const result = await fetch(baseApiUrl + 'save',
			{
				method: 'PUT',
				mode: 'cors',
				headers: {'Content-Type': 'application/json'},
				body: JSON.stringify({})
			});
			return await result.json()
		},

		start: async function (path, mode) {
			if (mode === undefined) { mode = 'normal'; }
			const res = this._post('pathfollow', {
				mode: mode,
				path: path,
			});
			return res;
		},

		stop: async function(mode) {
			// console.log('UDNav(', id, ').stop(mode=', mode, ') called');
			const result = await fetch(baseApiUrl + 'pathfollow',
					{
						method: 'DELETE',
						mode: 'cors',
						headers: {'Content-Type': 'application/json'},
					});
			const res = await result.json();
			// console.log(' - result:', res);
			// console.log('UDNav(', id, ').stop() exit');
			return res;
		},

		resume: async function() {
			// console.log('UDNav(', id, ').resume() called');
			const result = await fetch(baseApiUrl + 'pathfollow',
					{
						method: 'PUT',
						mode: 'cors',
						body: JSON.stringify({
							mode: 'resume'
						}),
						headers: {'Content-Type': 'application/json'},
					});
			const res = await result.json();
			// console.log(' - result:', res);
			// console.log('UDNav(', id, ').resume() exit');
			return res;
		},

		suspend: async function() {
			// console.log('UDNav(', id, ').suspend() called');
			const result = await fetch(baseApiUrl + 'pathfollow',
					{
						method: 'PUT',
						mode: 'cors',
						body: JSON.stringify({
							mode: 'suspend'
						}),
						headers: {'Content-Type': 'application/json'},
					});
			const res = await result.json();
			//console.log(' - result:', res);
			// console.log('UDNav(', id, ').suspend() exit');
			return res;
		},

		/// PATHをロードします。
		/// pathId ・・・記憶スロット番号
		load_path: async function(pathId) {
			const result = await fetch(baseApiUrl + 'path/', {  method: 'PUT',
																mode: 'cors',
																headers: {'Content-Type': 'application/json'},
																body: JSON.stringify({  'function': 'load',
																						'pathId': pathId}) });
			return result.json();
		},

		save_path: async function(pathId, path) {
			const body = {
				'function': 'save',
				'pathId': pathId,
				'path': path
			};
			const result = await fetch(baseApiUrl + 'path/',
						{
							method: 'PUT',
							mode: 'cors',
							headers: {'Content-Type': 'application/json'},
							body: JSON.stringify(body)
						});
			return result.json();
		},


		get_follower_param: async function(index) {
			let info = await fetch(baseApiUrl + 'pathfollow/param');
			const result = info.json();
			return result
		},

		set_follower_param: async function(index, param) {
			let info = await fetch(baseApiUrl + 'pathfollow/param',
				{
					method: 'PUT',
					mode: 'cors',
					headers: {'Content-Type': 'application/json'},
					body: JSON.stringify(param)
				});
			const result = info.json();
			return result
		},

		get_path: async function(index) {
			let info = await fetch(baseApiUrl + 'path');
			const result = info.json();
			return result
		},
		
		get_debug_message: async function (client_name) {
			const result = await fetch(baseApiUrl + 'debug_message');
			return result.json();
		},

		_get: async function(path) {
			const result = await fetch(baseApiUrl + path);
			return result.json();
		},

		_put: async function(path, body) {
			const r = await fetch(baseApiUrl + path, 
				{ 	method: 'PUT', mode: 'cors', headers: {'Content-Type': 'application/json'},
					body: JSON.stringify(body)
				});
			return r.json();
		},

		_post: async function(path, body) {
			const r = await fetch(baseApiUrl + path, 
				{ 	method: 'POST', mode: 'cors', headers: {'Content-Type': 'application/json'},
					body: JSON.stringify(body)
				});
			return r.json();
		},

		_delete: async function(path) {
			const r = await fetch(baseApiUrl + path, {method: 'DELETE', mode: 'cors'});
			return r.json();
		},

		plan_dock: async function(otherHost, pose) {
			return await this._put('dock', { host: otherHost, pose: pose });
		},

		gate_open: async function() {
			return await this._put('gate', {'mode': 'open'});
		},

		gate_close: async function() {
			return await this._put('gate', {'mode': 'close'});
		},

	    magnet_on: async function() {
		return await this._post('magnet', {'mode': 1});
	    },

	    magnet_off: async function() {
		return await this._delete('magnet');
	    },

		is_holding: async function() {
			const result = await fetch(baseApiUrl + "holding");
			const j = await result.json();
			// console.log('result:', j);;
			return j.active;
		},

		start_holding: async function() {
			return await this._post('holding', {'active': true});
		},

		stop_holding: async function() {
			return await this._delete('holding');
		},

		get_version: async function() {
			return await this._get('version');
		},

		get_path_labels: async function() {
			return await this._get('path_labels')
		},

		get_other_robot_info:  async function() {
			return await this._get('other_robot_info');
		}

  };
}
