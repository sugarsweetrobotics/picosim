



///----------------------------------------------
//グローバル変数にmapとplineを設定
//var map;
var plines = [];

let version = "1.1.0";

var periodically_update_goal_markers =true;
var periodically_update_goal_markers_count = 0;
var periodically_update_goal_markers_rate = 10;

var loop_sleep_time = 1000;

var show_other_robot_mode = false;
var other_robot_host = "localhost:8001";
var other_robot_marker = undefined;

var robots = [
  ];

const ikadaSize = 30;
const icons = [new L.Icon({iconUrl: 'static/js/icons/robot_red.png',
			 shadowUrl: '',
			 iconSize: [ikadaSize, ikadaSize],
			 iconAnchor: [ikadaSize/2, ikadaSize/2],
			 popupAnchor: [20, 20],
			 shadowSize: [41, 41] }),
	     new L.Icon({iconUrl: 'static/js/icons/robot_green.png',
			 shadowUrl: '',
			 iconSize: [ikadaSize, ikadaSize],
			 iconAnchor: [ikadaSize/2, ikadaSize/2],
			 popupAnchor: [20, 20],
			 shadowSize: [41, 41] }),
		 new L.Icon({iconUrl: 'static/js/icons/robot_blue.png',
			 shadowUrl: '',
			 iconSize: [ikadaSize, ikadaSize],
			 iconAnchor: [ikadaSize/2, ikadaSize/2],
			 popupAnchor: [20, 20],
			 shadowSize: [41, 41] })
	    ];


var simulator = null;

async function get_origin() {
	console.log('main.js: get_origin() called.')
	let info = await fetch('/api/origin');
	console.info('main.js: get_origin() called. origin=', info)
	return info.json();
}

async function setup() {
	console.log('main.js: setup() called');
    const originInfo = await get_origin();
    V.map = setupMap(originInfo);
	V.setOrigin(originInfo);
	simulator = new picosim.PicoSim();
	await simulator.setup();
	let robots = simulator.robots();
    V.robotMarkers = setupRobotMarker(await Promise.all(robots.map(async (robot)=>{return await robot.get_info()})), V.map);

	const sversion = await simulator.get_version();
	document.getElementById("top_version_server").innerHTML = "バックエンド: Ver." + sversion;
	/// バージョンの更新
	// document.getElementById("top_version_front").innerHTML = "フロントエンド: Ver." + version;
	document.getElementById("top_version_script").innerHTML = "スクリプト: Ver." + version;


	V.updatePathMarkerPosition();
	setInterval(clock_loop, 1000);
	setInterval(robot_info_loop, 3000);
	setInterval(update_bottom_view, 3000);
	setInterval(update_robot_marker_position, 1000);

	setTimeout(loop, loop_sleep_time);

}

async function update_robot_marker_position() {
	return await V.updateRobotMarkerPosition();
}


async function loop() {
    setTimeout(loop, loop_sleep_time);

	V.updatePathMarkerPosition();
}


function clock_loop() {
	let nowTime = new Date(); //  現在日時を得る
	const nowHour = nowTime.getHours(); // 時を抜き出す
	const nowMin  = nowTime.getMinutes(); // 分を抜き出す
	const nowSec  = nowTime.getSeconds(); // 秒を抜き出す
	const msg = nowTime.getFullYear() + "年" + (nowTime.getMonth()+1).toString().padStart(2, '0') + "月" + nowTime.getDate().toString().padStart(2, '0') + "日"
		+ nowHour.toString().padStart(2, '0') + ":" + nowMin.toString().padStart(2, '0') + ":" + nowSec.toString().padStart(2, '0');
	let clock_div = document.getElementById('clock_div');
	if (clock_div) {
		clock_div.innerHTML = msg;
	}
}

async function update_bottom_view() {
	let robots = simulator.robots();
	for (let i = 0;i < robots.length;i++) {
		const info = robots[i].info();
		// console.log('update_bottom_view(' + i  + '):' , info)
		let name_div = document.getElementById('robot' + i + '_name_div');
		if (name_div !== null) {
			name_div.innerHTML = '名前:' + info.name;
		}
		let bat_div = document.getElementById('robot' + i + '_battery_div');
		if (bat_div !== null) {
			bat_div.innerHTML = '電源電圧:' + info.battery_voltage.toFixed(2, 0) + " [V]";
		}
		let pos_div = document.getElementById('robot' + i + '_position_div');
		if (pos_div !== null) {
			pos_div.innerHTML = '位置: 経度' + info.current_pose_gps.longitude.toFixed(5, 0) + ',緯度'+info.current_pose_gps.latitude.toFixed(5, 0) + ',角度'+info.current_pose_gps.azimuth.toFixed(3,0);
		}
	}
}

async function robot_info_loop() {
	const results = simulator.robots().map((r) => {return r.fetch_info();});
	await Promise.all(results);
}



function setupMap(originInfo) {
    let map = L.map('mapcontainer', { zoomControl: false });
	let mpoint = [originInfo.gps.latitude, originInfo.gps.longitude];

    L.tileLayer('https://cyberjapandata.gsi.go.jp/xyz/std/{z}/{x}/{y}.png', {
        attribution: "<a href='https://maps.gsi.go.jp/development/ichiran.html' target='_blank'>地理院タイル</a>"
    }).addTo(map);
    map.on('click', onMapClick);    //地図のclickイベントでonMapClick関数を呼び出す


	var tileLayer = L.tileLayer('https://{s}.google.com/vt/lyrs=s,h&x={x}&y={y}&z={z}', {
		subdomains: ['mt0','mt1','mt2','mt3'],
		attribution: "<a href='https://developers.google.com/maps/documentation' target='_blank'>Google Map</a>",
		maxZoom: 21,
        maxNativeZoom: 21
	});
	tileLayer.addTo(map);
	map.setView(mpoint, 20);

	return map;
}


function setupRobotMarker(infos, map) {
    return infos.map((info, i)=>{
		let m = L.marker([info.current_pose_gps.latitude, info.current_pose_gps.longitude], {title: "Robot",
									icon: icons[i],
									rotationAngle: 0,
									zIndexOffset: 200,
									});
		m.bindPopup(L.popup().setContent("Robot")).addTo(map);
		return m;
    });
}




async function getDebugMessage() {
	const messages = await Promise.all(robots.map(async (robot) => {
		let msgs = await robot.get_debug_message();
		let v = Object.keys(msgs.msgs).map((key)=>{
			return key + ':' + msgs.msgs[key];
		});
		return v.join('<br />');
	}));
	return messages.join('');
}



function onMapClick(e) {
    V.onClicked(e);
}

function onLineClick(e) {
    //plineのclickイベントで呼び出される
    //plineに空の座標を入れて非表示にする
    pline.setLatLngs([]);
}




function onEditStartButtonClick(index) {
	V.startEditMode(index);
}

function onEditClearButtonClick(index) {
	V.editClearPath(index);
}

function onEditAddButtonClick(index) {
	if (V.isEditMode()) {
		if (V.isEditAddMode()) {
			V.editExitAddWaypointMode(index);
			document.getElementById('nav_add_button').innerHTML = '追加';
		} else {
			V.editEnterAddWaypointMode(index);
			document.getElementById('nav_add_button').innerHTML = '追加終了';
		}
	}
}


function onEditEndButtonClick(index) {
	V.stopEditMode(index);
}

function onVelocityButtonClick(index, vx, vy, wz) {
	const robots = simulator.robots();
	robots[index].set_target_velocity(vx, vy, wz);
}

function onNavButtonClick(index) {
	V.setSimpleGoalClickMode(index);
}

function onNavClearButtonClick(index) {
	V.clearSimpleGoals(index);
}


let displaying= '';
let buttonClasses = [
  "ud-nav",
  "ud-edit",
  "ud-gate",
  "ud-save",
  "ud-load",
  "ud-etc"
];

function onShowButtons(showClass) {
  if (showClass == displaying) {
	showClass = '';
  }
  buttonClasses.forEach((cls) => {
	if (cls === showClass) {
	  let elms = document.getElementsByClassName(cls);
	  for (let i = 0;i < elms.length;i++) {
		// elms[i].style.display = 'inline';
		elms[i].style.opacity = 1;
		elms[i].style.zindex = 0;
		elms[i].disabled = false;
		elms[i].style.pointerEvents = 'auto'
	  }
	} else {
	  let elms = document.getElementsByClassName(cls);
	  for (let i = 0;i < elms.length;i++) {
		//elms[i].style.display = 'none';
		elms[i].disabled = true;
		elms[i].style.opacity = 0;
		elms[i].style.pointerEvents = 'none'
	  }
	}
  });
  displaying = showClass;
}

function onEditBoxCancelButton(index, event) {
	V.downloadPathToEditBox(index);
}


function onEditBoxUploadButton(index, event) {
	V.uploadPathToEditBox(index);

	V.updatePathMarker();
}


async function onEditParamButtonClick(index) {
	let pathEditor = document.getElementById('nav_box');
	pathEditor.style.display = 'none';
	let paramEditor = document.getElementById('param_editor');
	paramEditor.style.display = 'inline';

	const param = await navs[index].get_follower_param(index);
	console.log('param:', param);
	document.getElementById('param_edit_box_input').value = jsyaml.dump(param);
}

function onSaveParamButtonClick(index) {
	navs[index].save_param().then( (result) => {
		showMessageToast(construct_message(result));
	});
}

function onEditParamCancelButtonClick(index) {
	let pathEditor = document.getElementById('nav_box');
	pathEditor.style.display = 'block';
	let paramEditor = document.getElementById('param_editor');
	paramEditor.style.display = 'none';
}


async function onEditParamUploadButtonClick(index) {
	const param = jsyaml.load(document.getElementById('param_edit_box_input').value);
	await navs[index].set_follower_param(index, param);
}

/********************************************/

async function main() {
    setup();
	await loop(true);
    //# await updateMarkerPosition(true);
    setTimeout(loop, 100);
}
window.addEventListener('DOMContentLoaded', main);


function showMessageDialog(title, message, on_ok, on_cancel) {
	let dialog = document.getElementById("message_dialog");
	dialog.style.opacity = 1;
	dialog.style.pointerEvents = 'auto'
	let dialogTitle = document.getElementById("message_dialog_title");
	dialogTitle.innerHTML = title;

	let dialogContent = document.getElementById("message_dialog_content");
	dialogContent.innerHTML = message;

	let buttonRegion = document.getElementById("message_dialog_button_region");

	let dialogButton = document.createElement("button");
	dialogButton.id = "message_dialog_button_ok";
	dialogButton.className = "message-dialog-button";
	dialogButton.innerHTML = "OK";
	dialogButton.style.pointerEvents = 'auto';

	//let dialogButton = document.getElementById("message_dialog_button_ok");
	let dialogCancelButton = document.createElement("button");
	dialogCancelButton.id = "message_dialog_button_cancel";
	dialogCancelButton.className = "message-dialog-button";
	dialogCancelButton.innerHTML = "CANCEL";
	dialogCancelButton.style.pointerEvents = 'auto';

	buttonRegion.appendChild(dialogCancelButton);
	buttonRegion.appendChild(dialogButton);


		console.log('onOK');
		dialogButton.addEventListener('click', (e) => {
		    console.log('on ok called7');
		    hideMessageDialog(on_ok, on_cancel);
	if (on_ok !== undefined) {
	    on_ok();
	}

		});


    dialogCancelButton.addEventListener('click', (e) => {
	hideMessageDialog(on_ok, on_cancel)
	if (on_cancel !== undefined) {
	    on_cancel();
	}

    });

}


function hideMessageDialog(on_ok, on_cancel) {
	let dialog = document.getElementById("message_dialog");
	dialog.style.opacity = 0;
	dialog.style.pointerEvents = 'none'
	let buttonRegion = document.getElementById("message_dialog_button_region");
	buttonRegion.innerHTML = '';
}

function onMessageDialogClickOK() {
	console.log('Message OK');
}


function showMessageToast(message) {
	let dialog = document.getElementById("message_toast");
	dialog.style.opacity = 1;
	dialog.style.pointerEvents = 'auto'
	let dialogContent = document.getElementById("message_toast_content");
	dialogContent.innerHTML = message;
	dialog.addEventListener('click', hideMessageToast);
	setTimeout(hideMessageToast, 3000);
}

function hideMessageToast() {
	let dialog = document.getElementById("message_toast");
	dialog.style.opacity = 0;
	dialog.style.pointerEvents = 'none'
}



/* --------------------------- */

/**
 *
 * @param {*} body
 * @returns
 */
function construct_message(body) {
	let message = '';
	if (body.success) {
		message += '成功(code=' + body.code + '):';
	} else {
		message += '<font color="red">失敗(code=' + body.code + ')</font>:';
	}
	message += body.message;
	return message;
}

/**
 * 軌道データの読込ボタンが押された
 * @param {*} robotId
 * @param {*} pathId
 */
function onLoadButtonClick(robotId, pathId) {
	navs[robotId].load_path(pathId).then( (result) => {
		if (result.success) {
			V.updatePathMarkerPosition(robotId, result.path);
		}
		showMessageToast(construct_message(result));
	});
}

/**
 * 軌道データの保存ボタンが押された
 * @param {*} robotId
 * @param {*} pathId
 */
function onSaveButtonClick(robotId, pathId) {
	navs[robotId].save_path(pathId, V.paths[robotId]).then( (result) => {
		showMessageToast(construct_message(result));
	});
}

////////////////////////////////////////////////////////////////////////

/**
 * ゲートを開くボタンが押された
 * @param {*} index
 */
function onGateOpenButtonClick(index) {
	navs[index].gate_open().then( (result) => {
		showMessageToast(construct_message(result));
	});
}

/**
 * ゲートを閉じるボタンが押された
 * @param {int} index
 */
function onGateCloseButtonClick(index) {
	navs[index].gate_close().then( (result) => {
		showMessageToast(construct_message(result));
	});
}

function onMagnetOnButtonClick(index) {
    navs[index].magnet_on().then( (result) => {
	showMessageToast(construct_message(result));
    });
}

function onMagnetOffButtonClick(index) {
    navs[index].magnet_off().then( (result) => {
	showMessageToast(construct_message(result));
    });

}


////////////////////////////////////////////////////////////////////////

async function onNavPlanDockButtonClick(index, otherRobotIndex) {
	if (otherRobotIndex === undefined) {
		fetch('/api/ud_nav/other_robot_host').then( async (response) => {
			let otherRobotIp = await response.json();
			return navs[index].plan_dock(otherRobotIp).then( (result) => {
				if (result.success) {
					V.setPath(index, result.path);
					V.readOnlyProps[index] = true;
					console.log('SAVE DOCK PATH');
			navs[index].save_path(-1, V.paths[index]).then( (result) => {
				showMessageToast(construct_message(result));
			});
					V.updatePathMarker();
				}
				showMessageToast(construct_message(result));
			});
		});

	} else {
		robots[otherRobotIndex].get_info().then( (info) => {
			return navs[index].plan_dock(info.host, info.pose).then( (result) => {
				if (result.success) {
					V.setPath(index, result.path);
					V.readOnlyProps[index] = true;
					console.log('SAVE DOCK PATH');
			navs[index].save_path(-1, V.paths[index]).then( (result) => {
				showMessageToast(construct_message(result));
			});
					V.updatePathMarker();
				}
				showMessageToast(construct_message(result));
			});
		});
	}
}

/////////////////////////////////////////////////////////////////////////

/**
 * 位置保持ボタンが押された
 * @param {} index
 */
async function onHoldButtonClick(robotId) {
	if (! await (navs[robotId].is_holding()) ) {
		return navs[robotId].start_holding().then( (result) => {
			showMessageToast(construct_message(result));
		});
	} else {
		return navs[robotId].stop_holding().then( (result) => {
			showMessageToast(construct_message(result));
	 	});
	}
}

function onNavStartButtonClick(index) {
	navs[index].start(V.paths[index]).then( (result) => {
		showMessageToast(construct_message(result));
	});
}
function onNavStopButtonClick(index) {
	navs[index].stop().then( (result) => {
		showMessageToast(construct_message(result));
	});
}
function onNavResumeButtonClick(index) {
	navs[index].resume().then( (result) => {
		showMessageToast(construct_message(result));
	});
}
function onNavSuspendButtonClick(index) {
	navs[index].suspend().then( (result) => {
		showMessageToast(construct_message(result));
	});
}

function onNavReloadButtonClick(index) {
	navs[index].reload_param().then( (result) => {
		showMessageToast(construct_message(result));
	});
}

async function onVersionButtonClicked(index) {
	showMessageDialog("アップデート", "本当にアップデートしますか？", (e) => {
		console.log('アップデート開始・・・・');
		fetch('/api/fs/update', {
			method: 'PUT',mode: 'cors', headers: {'Content-Type': 'application/json'},
		}).then( async (response) => {
			console.log(response);
			let val = await response.json();
			showMessageToast(construct_message(val));
			if (val['success'])  {
				showMessageDialog("再起動", "アップデート成功。再起動しますか？", (e) => {
					fetch('/api/fs/restart', {
						method: 'PUT',mode: 'cors', headers: {'Content-Type': 'application/json'},
					}).then( async (response) => {
						console.log('restart OK');
						let val = await response.json();
						console.log('restart OK', val);
						showMessageToast(construct_message(val));
					});
				});
			} else {
				showMessageToast(construct_message(val));
			}
		});
	}, (e) => {console.log('cancel')});

}


async function onFSButtonClicked(index) {
	fetch('/api/fs/mode').then( async (response) => {
		let val = await response.json();
		if (val['mode'] === 'ro') {
			fetch('/api/fs/mode', {
				method: 'PUT',
				body: 'rw'
			}).then( async (r) => {
				let val = await r.json();
				showMessageToast(construct_message(val));
				document.getElementById("fs_button").innerHTML = "FS(rw)";
			}).catch( (e) => {
				console.error('onFSButtonClicked() error:', e);
			});
		} else {
			fetch('/api/fs/mode', {
				method: 'PUT',
				body: 'ro'
			}).then( async (r) => {
				let val = await r.json();
				showMessageToast(construct_message(val));
				document.getElementById("fs_button").innerHTML = "FS(ro)";
			}).catch( (e) => {
				console.error('onFSButtonClicked() error:', e);
			});
		}
	});
}
