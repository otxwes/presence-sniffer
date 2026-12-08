{
	"patcher": {
		"patching_rect": [0, 0, 800, 500],
		"boxes": [
			{
				"box": {
					"id": "obj-1",
					"maxclass": "newobj",
					"text": "udpreceive 9090",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [50, 50, 120, 23],
					"comment": "OSCreceive equivalent for raw OSC - use in a Max for Live device or standalone patch"
				}
			},
			{
				"box": {
					"id": "obj-2",
					"maxclass": "newobj",
					"text": "Tigersniff /density /churn /proximity /band_balance /rf_warmth /wifi_aps /wifi_busy /purity /interference /voice_count /voice_brightness /articulation /shadow /texture /color /dry_wet",
					"numinlets": 1,
					"numoutlets": 17,
					"outlettype": ["", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", ""],
					"patching_rect": [50, 100, 720, 23],
					"comment": "route OSC addresses -> change their name to 'Tigersniff OSCRoute' if using the OSC extras"
				}
			},
			{
				"box": {
					"id": "obj-3",
					"maxclass": "newobj",
					"text": "OSC-route /density /churn /proximity /band_balance /rf_warmth /wifi_aps /wifi_busy /purity /interference /voice_count /voice_brightness /articulation /shadow /texture /color /dry_wet",
					"numinlets": 1,
					"numoutlets": 17,
					"outlettype": ["", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", ""],
					"patching_rect": [50, 100, 720, 23],
					"comment": "expected addresses from python osc_bridge.py"
				}
			},
			{
				"box": {
					"id": "obj-5",
					"maxclass": "number",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [400, 100, 80, 23],
					"comment": "wifi_aps - unique AP BSSIDs (harmonic/register density)"
				}
			},
			{
				"box": {
					"id": "obj-6",
					"maxclass": "flonum",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [400, 130, 80, 23],
					"comment": "wifi_busy - non-beacon frames/sec (texture / delay)"
				}
			},
			{
				"box": {
					"id": "obj-7",
					"maxclass": "flonum",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [400, 160, 80, 23],
					"comment": "rf_warmth - 0..1 RF weather (pitch drift)"
				}
			},
			{
				"box": {
					"id": "obj-10",
					"maxclass": "newobj",
					"text": "prepend set",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [50, 140, 80, 23],
					"comment": "/purity"
				}
			},
			{
				"box": {
					"id": "obj-11",
					"maxclass": "newobj",
					"text": "prepend set",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [50, 170, 80, 23],
					"comment": "/interference"
				}
			},
			{
				"box": {
					"id": "obj-12",
					"maxclass": "newobj",
					"text": "prepend set",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [50, 200, 80, 23],
					"comment": "/voice_count"
				}
			},
			{
				"box": {
					"id": "obj-13",
					"maxclass": "newobj",
					"text": "prepend set",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [50, 230, 80, 23],
					"comment": "/voice_brightness"
				}
			},
			{
				"box": {
					"id": "obj-14",
					"maxclass": "newobj",
					"text": "prepend set",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [50, 260, 80, 23],
					"comment": "/articulation"
				}
			},
			{
				"box": {
					"id": "obj-15",
					"maxclass": "newobj",
					"text": "prepend set",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [50, 290, 80, 23],
					"comment": "/shadow"
				}
			},
			{
				"box": {
					"id": "obj-16",
					"maxclass": "newobj",
					"text": "prepend set",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [50, 320, 80, 23],
					"comment": "/texture"
				}
			},
			{
				"box": {
					"id": "obj-17",
					"maxclass": "newobj",
					"text": "prepend set",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [50, 350, 80, 23],
					"comment": "/color"
				}
			},
			{
				"box": {
					"id": "obj-18",
					"maxclass": "newobj",
					"text": "prepend set",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [50, 380, 80, 23],
					"comment": "/dry_wet"
				}
			},
			{
				"box": {
					"id": "obj-19",
					"maxclass": "flonum",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [190, 140, 80, 23],
					"comment": "purity 1 pristine .. 0 saturated"
				}
			},
			{
				"box": {
					"id": "obj-20",
					"maxclass": "flonum",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [190, 170, 80, 23],
					"comment": "interference 1 - purity"
				}
			},
			{
				"box": {
					"id": "obj-21",
					"maxclass": "number",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [190, 200, 80, 23],
					"comment": "voices 0..8"
				}
			},
			{
				"box": {
					"id": "obj-22",
					"maxclass": "flonum",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [190, 230, 80, 23],
					"comment": "brightness 0..1"
				}
			},
			{
				"box": {
					"id": "obj-23",
					"maxclass": "flonum",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [190, 260, 80, 23],
					"comment": "articulation pulse 0..1"
				}
			},
			{
				"box": {
					"id": "obj-24",
					"maxclass": "flonum",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [190, 290, 80, 23],
					"comment": "shadow 0..1"
				}
			},
			{
				"box": {
					"id": "obj-25",
					"maxclass": "flonum",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [190, 320, 80, 23],
					"comment": "texture 0..1"
				}
			},
			{
				"box": {
					"id": "obj-26",
					"maxclass": "flonum",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [190, 350, 80, 23],
					"comment": "color -1 wifi .. +1 ble"
				}
			},
			{
				"box": {
					"id": "obj-27",
					"maxclass": "flonum",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [190, 380, 80, 23],
					"comment": "dry_wet 0 dry .. 1 wet"
				}
			},
			{
				"box": {
					"id": "obj-4",
					"maxclass": "comment",
					"text": "Mapping ideas (PLAN Phase 3):\n- /proximity  -> volume / filter cutoff sweep\n- /churn      -> bitcrush depth / transient artifacts\n- /density    -> delay feedback, granular glitch rate\n- /rf_warmth  -> pitch drift\n- /wifi_aps   -> harmonic/register density\n- /wifi_busy  -> texture / delay / filter movement\n\nDerived sound lane (sound.py):\n- /voice_count      -> voice allocation / polyphony\n- /voice_brightness -> filter cutoff / harmonic tilt\n- /articulation     -> transient / envelope attack\n- /shadow           -> mute / mask amount\n- /texture          -> grain / delay character\n- /color            -> stereo placement\n- /dry_wet          -> reverb / wet blend\n\nPipe the values through 'mute'/'tremol' or scale + live.remote for sidechain-free automation and you can play the crowd.",
					"patching_rect": [400, 200, 360, 260]
				}
			}
		],
		"lines": [
			{
				"patchline": {
					"source": ["obj-1", 0],
					"destination": ["obj-3", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-3", 4],
					"destination": ["obj-7", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-3", 5],
					"destination": ["obj-5", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-3", 6],
					"destination": ["obj-6", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-3", 7],
					"destination": ["obj-10", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-10", 0],
					"destination": ["obj-19", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-3", 8],
					"destination": ["obj-11", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-11", 0],
					"destination": ["obj-20", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-3", 9],
					"destination": ["obj-12", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-12", 0],
					"destination": ["obj-21", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-3", 10],
					"destination": ["obj-13", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-13", 0],
					"destination": ["obj-22", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-3", 11],
					"destination": ["obj-14", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-14", 0],
					"destination": ["obj-23", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-3", 12],
					"destination": ["obj-15", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-15", 0],
					"destination": ["obj-24", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-3", 13],
					"destination": ["obj-16", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-16", 0],
					"destination": ["obj-25", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-3", 14],
					"destination": ["obj-17", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-17", 0],
					"destination": ["obj-26", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-3", 15],
					"destination": ["obj-18", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-18", 0],
					"destination": ["obj-27", 0]
				}
			}
		]
	}
}
