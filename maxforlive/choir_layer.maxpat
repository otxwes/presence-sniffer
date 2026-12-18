{
	"patcher": {
		"patching_rect": [
			0.0,
			0.0,
			1200.0,
			1620.0
		],
		"devicewidth": 280.0,
		"description": "The Choir \u2014 source-agnostic sensor layer (Max for Live audio effect)",
		"boxes": [
			{
				"box": {
					"id": "ui-title",
					"maxclass": "live.comment",
					"text": "THE CHOIR \u2014 choir layer",
					"numinlets": 1,
					"numoutlets": 0,
					"patching_rect": [
						40.0,
						20.0,
						220.0,
						16.0
					],
					"presentation": 1,
					"presentation_rect": [
						16.0,
						8.0,
						200.0,
						16.0
					]
				}
			},
			{
				"box": {
					"id": "dial-voice",
					"maxclass": "live.dial",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"patching_rect": [
						40.0,
						60.0,
						44.0,
						47.0
					],
					"presentation": 1,
					"presentation_rect": [
						16.0,
						34.0,
						44.0,
						44.0
					],
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_type": 0,
							"parameter_initial_enable": 1,
							"parameter_shortname": "Voice",
							"parameter_longname": "voice_level",
							"parameter_linknames": 1,
							"parameter_modmode": 2,
							"parameter_unitstyle": 0,
							"parameter_mmin": 0.0,
							"parameter_mmax": 1.0,
							"parameter_initial": [
								1.0
							]
						}
					},
					"varname": "voice_level"
				}
			},
			{
				"box": {
					"id": "dial-shadow",
					"maxclass": "live.dial",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"patching_rect": [
						100.0,
						60.0,
						44.0,
						47.0
					],
					"presentation": 1,
					"presentation_rect": [
						72.0,
						34.0,
						44.0,
						44.0
					],
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_type": 0,
							"parameter_initial_enable": 1,
							"parameter_shortname": "Shadow",
							"parameter_longname": "shadow_level",
							"parameter_linknames": 1,
							"parameter_modmode": 2,
							"parameter_unitstyle": 0,
							"parameter_mmin": 0.0,
							"parameter_mmax": 1.0,
							"parameter_initial": [
								1.0
							]
						}
					},
					"varname": "shadow_level"
				}
			},
			{
				"box": {
					"id": "dial-master",
					"maxclass": "live.dial",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"patching_rect": [
						160.0,
						60.0,
						44.0,
						47.0
					],
					"presentation": 1,
					"presentation_rect": [
						128.0,
						34.0,
						44.0,
						44.0
					],
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_type": 0,
							"parameter_initial_enable": 1,
							"parameter_shortname": "Master",
							"parameter_longname": "master",
							"parameter_linknames": 1,
							"parameter_modmode": 2,
							"parameter_unitstyle": 0,
							"parameter_mmin": 0.0,
							"parameter_mmax": 1.0,
							"parameter_initial": [
								0.9
							]
						}
					},
					"varname": "master"
				}
			},
			{
				"box": {
					"id": "dial-sens",
					"maxclass": "live.dial",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"patching_rect": [
						220.0,
						60.0,
						44.0,
						47.0
					],
					"presentation": 1,
					"presentation_rect": [
						184.0,
						34.0,
						44.0,
						44.0
					],
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_type": 0,
							"parameter_initial_enable": 1,
							"parameter_shortname": "Sensitivity",
							"parameter_longname": "sensitivity",
							"parameter_linknames": 1,
							"parameter_modmode": 2,
							"parameter_unitstyle": 0,
							"parameter_mmin": 0.25,
							"parameter_mmax": 4.0,
							"parameter_initial": [
								1.0
							]
						}
					},
					"varname": "sensitivity"
				}
			},
			{
				"box": {
					"id": "status",
					"maxclass": "live.toggle",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"parameter_enable": 1,
					"patching_rect": [
						900.0,
						60.0,
						24.0,
						24.0
					],
					"presentation": 1,
					"presentation_rect": [
						236.0,
						44.0,
						24.0,
						24.0
					],
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_linknames": 1,
							"parameter_longname": "feed_status",
							"parameter_shortname": "Feed",
							"parameter_type": 2,
							"parameter_mmax": 1.0,
							"parameter_enum": [
								"lost",
								"live"
							],
							"parameter_initial_enable": 1,
							"parameter_initial": [
								0
							]
						}
					},
					"varname": "feed_status"
				}
			},
			{
				"box": {
					"id": "ui-voice",
					"maxclass": "live.comment",
					"text": "Voice",
					"numinlets": 1,
					"numoutlets": 0,
					"patching_rect": [
						40.0,
						120.0,
						44.0,
						14.0
					],
					"presentation": 1,
					"presentation_rect": [
						16.0,
						80.0,
						44.0,
						14.0
					]
				}
			},
			{
				"box": {
					"id": "ui-shadow",
					"maxclass": "live.comment",
					"text": "Shadow",
					"numinlets": 1,
					"numoutlets": 0,
					"patching_rect": [
						100.0,
						120.0,
						44.0,
						14.0
					],
					"presentation": 1,
					"presentation_rect": [
						72.0,
						80.0,
						44.0,
						14.0
					]
				}
			},
			{
				"box": {
					"id": "ui-master",
					"maxclass": "live.comment",
					"text": "Master",
					"numinlets": 1,
					"numoutlets": 0,
					"patching_rect": [
						160.0,
						120.0,
						44.0,
						14.0
					],
					"presentation": 1,
					"presentation_rect": [
						128.0,
						80.0,
						44.0,
						14.0
					]
				}
			},
			{
				"box": {
					"id": "ui-sens",
					"maxclass": "live.comment",
					"text": "Sensitivity",
					"numinlets": 1,
					"numoutlets": 0,
					"patching_rect": [
						220.0,
						120.0,
						60.0,
						14.0
					],
					"presentation": 1,
					"presentation_rect": [
						184.0,
						80.0,
						60.0,
						14.0
					]
				}
			},
			{
				"box": {
					"id": "ui-feed",
					"maxclass": "live.comment",
					"text": "Feed",
					"numinlets": 1,
					"numoutlets": 0,
					"patching_rect": [
						900.0,
						120.0,
						40.0,
						14.0
					],
					"presentation": 1,
					"presentation_rect": [
						236.0,
						80.0,
						40.0,
						14.0
					]
				}
			},
			{
				"box": {
					"id": "c-help",
					"maxclass": "comment",
					"text": "OSC in: udpreceive 9090 -> route (16 addresses).\nWatchdog: no OSC for 3 s -> dry fallback; status toggle 0/1.\nSensitivity dial -> /sensitivity -> 192.168.50.2:9091 (range 0.25-4.0).\nDry/wet: dry*(1-dw) + wet*dw, smoothed 50 ms; output clipped -0.9..0.9.",
					"numinlets": 1,
					"numoutlets": 0,
					"patching_rect": [
						40.0,
						160.0,
						520.0,
						70.0
					]
				}
			},
			{
				"box": {
					"id": "udp",
					"maxclass": "newobj",
					"text": "udpreceive 9090",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						40.0,
						250.0,
						105.0,
						22.0
					],
					"outlettype": [
						""
					]
				}
			},
			{
				"box": {
					"id": "rt",
					"maxclass": "newobj",
					"text": "route /density /churn /proximity /band_balance /rf_warmth /wifi_aps /wifi_busy /purity /interference /voice_count /voice_brightness /articulation /shadow /texture /color /dry_wet",
					"numinlets": 1,
					"numoutlets": 17,
					"patching_rect": [
						40.0,
						290.0,
						760.0,
						22.0
					],
					"outlettype": [
						"",
						"",
						"",
						"",
						"",
						"",
						"",
						"",
						"",
						"",
						"",
						"",
						"",
						"",
						"",
						"",
						""
					]
				}
			},
			{
				"box": {
					"id": "lb",
					"maxclass": "newobj",
					"text": "loadbang",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						40.0,
						330.0,
						56.0,
						22.0
					],
					"outlettype": [
						"bang"
					]
				}
			},
			{
				"box": {
					"id": "wd-trig",
					"maxclass": "newobj",
					"text": "t b",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						200.0,
						330.0,
						45.0,
						22.0
					],
					"outlettype": [
						"bang"
					]
				}
			},
			{
				"box": {
					"id": "wd-timer",
					"maxclass": "newobj",
					"text": "timer",
					"numinlets": 2,
					"numoutlets": 2,
					"patching_rect": [
						200.0,
						370.0,
						45.0,
						22.0
					],
					"outlettype": [
						"float",
						""
					]
				}
			},
			{
				"box": {
					"id": "wd-metro",
					"maxclass": "newobj",
					"text": "metro 500",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						40.0,
						370.0,
						63.0,
						22.0
					],
					"outlettype": [
						"bang"
					]
				}
			},
			{
				"box": {
					"id": "wd-gt",
					"maxclass": "newobj",
					"text": "> 3000",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						200.0,
						410.0,
						45.0,
						22.0
					],
					"outlettype": [
						"int"
					]
				}
			},
			{
				"box": {
					"id": "wd-sel",
					"maxclass": "newobj",
					"text": "select 1",
					"numinlets": 2,
					"numoutlets": 2,
					"patching_rect": [
						200.0,
						450.0,
						56.0,
						22.0
					],
					"outlettype": [
						"bang",
						""
					]
				}
			},
			{
				"box": {
					"id": "msg-lost",
					"maxclass": "message",
					"text": "0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						200.0,
						490.0,
						30.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "msg-alive",
					"maxclass": "message",
					"text": "1",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						260.0,
						490.0,
						30.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "gate-store",
					"maxclass": "newobj",
					"text": "f 0",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						220.0,
						530.0,
						45.0,
						22.0
					],
					"outlettype": [
						""
					]
				}
			},
			{
				"box": {
					"id": "gate-remit",
					"maxclass": "newobj",
					"text": "t b",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						220.0,
						570.0,
						45.0,
						22.0
					],
					"outlettype": [
						"bang"
					]
				}
			},
			{
				"box": {
					"id": "dw-store",
					"maxclass": "newobj",
					"text": "f 0",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						340.0,
						330.0,
						45.0,
						22.0
					],
					"outlettype": [
						""
					]
				}
			},
			{
				"box": {
					"id": "dw-mul",
					"maxclass": "newobj",
					"text": "*",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						340.0,
						370.0,
						45.0,
						22.0
					],
					"outlettype": [
						""
					]
				}
			},
			{
				"box": {
					"id": "wet-pack",
					"maxclass": "newobj",
					"text": "pack 0. 50",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						340.0,
						410.0,
						70.0,
						22.0
					],
					"outlettype": [
						""
					]
				}
			},
			{
				"box": {
					"id": "wet-line",
					"maxclass": "newobj",
					"text": "line~ 0",
					"numinlets": 2,
					"numoutlets": 2,
					"patching_rect": [
						340.0,
						450.0,
						49.0,
						22.0
					],
					"outlettype": [
						"signal",
						"bang"
					]
				}
			},
			{
				"box": {
					"id": "dry-scale",
					"maxclass": "newobj",
					"text": "scale 0. 1. 1. 0.",
					"numinlets": 6,
					"numoutlets": 1,
					"patching_rect": [
						440.0,
						370.0,
						119.0,
						22.0
					],
					"outlettype": [
						""
					]
				}
			},
			{
				"box": {
					"id": "dry-pack",
					"maxclass": "newobj",
					"text": "pack 0. 50",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						440.0,
						410.0,
						70.0,
						22.0
					],
					"outlettype": [
						""
					]
				}
			},
			{
				"box": {
					"id": "dry-line",
					"maxclass": "newobj",
					"text": "line~ 0",
					"numinlets": 2,
					"numoutlets": 2,
					"patching_rect": [
						440.0,
						450.0,
						49.0,
						22.0
					],
					"outlettype": [
						"signal",
						"bang"
					]
				}
			},
			{
				"box": {
					"id": "vc-sel",
					"maxclass": "newobj",
					"text": "select 0 1 2 3 4 5 6 7 8",
					"numinlets": 1,
					"numoutlets": 10,
					"patching_rect": [
						800.0,
						330.0,
						168.0,
						22.0
					],
					"outlettype": [
						"bang",
						"bang",
						"bang",
						"bang",
						"bang",
						"bang",
						"bang",
						"bang",
						"bang",
						""
					]
				}
			},
			{
				"box": {
					"id": "vc-msg-0",
					"maxclass": "message",
					"text": "target 1, 0, target 2, 0, target 3, 0, target 4, 0, target 5, 0, target 6, 0, target 7, 0, target 8, 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						800.0,
						370.0,
						420.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "vc-msg-1",
					"maxclass": "message",
					"text": "target 1, 1, target 2, 0, target 3, 0, target 4, 0, target 5, 0, target 6, 0, target 7, 0, target 8, 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						820.0,
						398.0,
						420.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "vc-msg-2",
					"maxclass": "message",
					"text": "target 1, 1, target 2, 1, target 3, 0, target 4, 0, target 5, 0, target 6, 0, target 7, 0, target 8, 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						840.0,
						426.0,
						420.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "vc-msg-3",
					"maxclass": "message",
					"text": "target 1, 1, target 2, 1, target 3, 1, target 4, 0, target 5, 0, target 6, 0, target 7, 0, target 8, 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						860.0,
						454.0,
						420.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "vc-msg-4",
					"maxclass": "message",
					"text": "target 1, 1, target 2, 1, target 3, 1, target 4, 1, target 5, 0, target 6, 0, target 7, 0, target 8, 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						880.0,
						482.0,
						420.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "vc-msg-5",
					"maxclass": "message",
					"text": "target 1, 1, target 2, 1, target 3, 1, target 4, 1, target 5, 1, target 6, 0, target 7, 0, target 8, 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						900.0,
						510.0,
						420.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "vc-msg-6",
					"maxclass": "message",
					"text": "target 1, 1, target 2, 1, target 3, 1, target 4, 1, target 5, 1, target 6, 1, target 7, 0, target 8, 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						920.0,
						538.0,
						420.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "vc-msg-7",
					"maxclass": "message",
					"text": "target 1, 1, target 2, 1, target 3, 1, target 4, 1, target 5, 1, target 6, 1, target 7, 1, target 8, 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						940.0,
						566.0,
						420.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "vc-msg-8",
					"maxclass": "message",
					"text": "target 1, 1, target 2, 1, target 3, 1, target 4, 1, target 5, 1, target 6, 1, target 7, 1, target 8, 1",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						960.0,
						594.0,
						420.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "poly",
					"maxclass": "newobj",
					"text": "poly~ voice 8",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						800.0,
						650.0,
						100.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "bright-scale",
					"maxclass": "newobj",
					"text": "scale 0. 1. 300. 6000.",
					"numinlets": 6,
					"numoutlets": 1,
					"patching_rect": [
						40.0,
						600.0,
						154.0,
						22.0
					],
					"outlettype": [
						""
					]
				}
			},
			{
				"box": {
					"id": "bright-pack",
					"maxclass": "newobj",
					"text": "pack 0. 100",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						40.0,
						640.0,
						77.0,
						22.0
					],
					"outlettype": [
						""
					]
				}
			},
			{
				"box": {
					"id": "bright-line",
					"maxclass": "newobj",
					"text": "line~ 300.",
					"numinlets": 2,
					"numoutlets": 2,
					"patching_rect": [
						40.0,
						680.0,
						70.0,
						22.0
					],
					"outlettype": [
						"signal",
						"bang"
					]
				}
			},
			{
				"box": {
					"id": "voice-filt",
					"maxclass": "newobj",
					"text": "onepole~ 400",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						900.0,
						700.0,
						84.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "art-gt",
					"maxclass": "newobj",
					"text": "> 0.5",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						40.0,
						730.0,
						45.0,
						22.0
					],
					"outlettype": [
						"int"
					]
				}
			},
			{
				"box": {
					"id": "art-sel",
					"maxclass": "newobj",
					"text": "select 1",
					"numinlets": 2,
					"numoutlets": 2,
					"patching_rect": [
						40.0,
						770.0,
						56.0,
						22.0
					],
					"outlettype": [
						"bang",
						""
					]
				}
			},
			{
				"box": {
					"id": "art-msg",
					"maxclass": "message",
					"text": "1 5 0 250",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						40.0,
						810.0,
						90.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "art-line",
					"maxclass": "newobj",
					"text": "line~ 0",
					"numinlets": 2,
					"numoutlets": 2,
					"patching_rect": [
						40.0,
						850.0,
						49.0,
						22.0
					],
					"outlettype": [
						"signal",
						"bang"
					]
				}
			},
			{
				"box": {
					"id": "ping-noise",
					"maxclass": "newobj",
					"text": "noise~",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						200.0,
						730.0,
						45.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "ping-filt",
					"maxclass": "newobj",
					"text": "onepole~ 2500",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						200.0,
						770.0,
						91.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "ping-env-mul",
					"maxclass": "newobj",
					"text": "*~",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						200.0,
						810.0,
						45.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "ping-gain",
					"maxclass": "newobj",
					"text": "*~ 0.06",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						200.0,
						850.0,
						49.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "voice-sum",
					"maxclass": "newobj",
					"text": "+~",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						500.0,
						800.0,
						45.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "vb-scale",
					"maxclass": "newobj",
					"text": "scale -1. 1. 0. 1.",
					"numinlets": 6,
					"numoutlets": 1,
					"patching_rect": [
						340.0,
						600.0,
						126.0,
						22.0
					],
					"outlettype": [
						""
					]
				}
			},
			{
				"box": {
					"id": "sb-scale",
					"maxclass": "newobj",
					"text": "scale 0. 1. 1. 0.",
					"numinlets": 6,
					"numoutlets": 1,
					"patching_rect": [
						500.0,
						600.0,
						119.0,
						22.0
					],
					"outlettype": [
						""
					]
				}
			},
			{
				"box": {
					"id": "vb-sig",
					"maxclass": "newobj",
					"text": "sig~ 0.",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						340.0,
						640.0,
						49.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "sb-sig",
					"maxclass": "newobj",
					"text": "sig~ 0.",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						500.0,
						640.0,
						49.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "vl-sig",
					"maxclass": "newobj",
					"text": "sig~ 1.",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						40.0,
						880.0,
						49.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "sl-sig",
					"maxclass": "newobj",
					"text": "sig~ 1.",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						160.0,
						880.0,
						49.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "master-sig",
					"maxclass": "newobj",
					"text": "sig~ 0.9",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						280.0,
						880.0,
						56.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "voice-gain-mul",
					"maxclass": "newobj",
					"text": "*~",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						340.0,
						680.0,
						45.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "voice-gain-apply",
					"maxclass": "newobj",
					"text": "*~",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						500.0,
						840.0,
						45.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "ltd",
					"maxclass": "newobj",
					"text": "live.thisdevice",
					"numinlets": 1,
					"numoutlets": 3,
					"patching_rect": [
						900.0,
						200.0,
						105.0,
						22.0
					],
					"outlettype": [
						"bang",
						"int",
						"int"
					]
				}
			},
			{
				"box": {
					"id": "sens-prepend",
					"maxclass": "newobj",
					"text": "prepend /sensitivity",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						760.0,
						240.0,
						140.0,
						22.0
					],
					"outlettype": [
						""
					]
				}
			},
			{
				"box": {
					"id": "sens-send",
					"maxclass": "newobj",
					"text": "udpsend 192.168.50.2 9091",
					"numinlets": 1,
					"numoutlets": 0,
					"patching_rect": [
						760.0,
						280.0,
						200.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "plug",
					"maxclass": "newobj",
					"text": "plugin~ 2",
					"numinlets": 2,
					"numoutlets": 2,
					"patching_rect": [
						40.0,
						950.0,
						63.0,
						22.0
					],
					"outlettype": [
						"signal",
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "plugout",
					"maxclass": "newobj",
					"text": "plugout~ 2",
					"numinlets": 2,
					"numoutlets": 2,
					"patching_rect": [
						900.0,
						1150.0,
						70.0,
						22.0
					],
					"outlettype": [
						"signal",
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "drive-scale",
					"maxclass": "newobj",
					"text": "scale 0. 1. 1. 8.",
					"numinlets": 6,
					"numoutlets": 1,
					"patching_rect": [
						200.0,
						950.0,
						119.0,
						22.0
					],
					"outlettype": [
						""
					]
				}
			},
			{
				"box": {
					"id": "drive-pack",
					"maxclass": "newobj",
					"text": "pack 0. 100",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						200.0,
						990.0,
						77.0,
						22.0
					],
					"outlettype": [
						""
					]
				}
			},
			{
				"box": {
					"id": "drive-line",
					"maxclass": "newobj",
					"text": "line~ 1.",
					"numinlets": 2,
					"numoutlets": 2,
					"patching_rect": [
						200.0,
						1030.0,
						56.0,
						22.0
					],
					"outlettype": [
						"signal",
						"bang"
					]
				}
			},
			{
				"box": {
					"id": "odL",
					"maxclass": "newobj",
					"text": "overdrive~ 1",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						400.0,
						1030.0,
						84.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "odR",
					"maxclass": "newobj",
					"text": "overdrive~ 1",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						520.0,
						1030.0,
						84.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "combd-scale",
					"maxclass": "newobj",
					"text": "scale 0. 1. 2. 20.",
					"numinlets": 6,
					"numoutlets": 1,
					"patching_rect": [
						200.0,
						1070.0,
						126.0,
						22.0
					],
					"outlettype": [
						""
					]
				}
			},
			{
				"box": {
					"id": "combd-pack",
					"maxclass": "newobj",
					"text": "pack 0. 150",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						200.0,
						1110.0,
						77.0,
						22.0
					],
					"outlettype": [
						""
					]
				}
			},
			{
				"box": {
					"id": "combd-line",
					"maxclass": "newobj",
					"text": "line~ 8.",
					"numinlets": 2,
					"numoutlets": 2,
					"patching_rect": [
						200.0,
						1150.0,
						56.0,
						22.0
					],
					"outlettype": [
						"signal",
						"bang"
					]
				}
			},
			{
				"box": {
					"id": "combf-scale",
					"maxclass": "newobj",
					"text": "scale 0. 1. 0. 0.7",
					"numinlets": 6,
					"numoutlets": 1,
					"patching_rect": [
						400.0,
						1070.0,
						126.0,
						22.0
					],
					"outlettype": [
						""
					]
				}
			},
			{
				"box": {
					"id": "combf-pack",
					"maxclass": "newobj",
					"text": "pack 0. 150",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						400.0,
						1110.0,
						77.0,
						22.0
					],
					"outlettype": [
						""
					]
				}
			},
			{
				"box": {
					"id": "combf-line",
					"maxclass": "newobj",
					"text": "line~ 0.3",
					"numinlets": 2,
					"numoutlets": 2,
					"patching_rect": [
						400.0,
						1150.0,
						63.0,
						22.0
					],
					"outlettype": [
						"signal",
						"bang"
					]
				}
			},
			{
				"box": {
					"id": "combL",
					"maxclass": "newobj",
					"text": "comb~ 50 8. 0.8 0.5 0.3",
					"numinlets": 5,
					"numoutlets": 1,
					"patching_rect": [
						400.0,
						1190.0,
						140.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "combR",
					"maxclass": "newobj",
					"text": "comb~ 50 8. 0.8 0.5 0.3",
					"numinlets": 5,
					"numoutlets": 1,
					"patching_rect": [
						560.0,
						1190.0,
						140.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "shcut-scale",
					"maxclass": "newobj",
					"text": "scale 0. 1. 6000. 600.",
					"numinlets": 6,
					"numoutlets": 1,
					"patching_rect": [
						200.0,
						1190.0,
						154.0,
						22.0
					],
					"outlettype": [
						""
					]
				}
			},
			{
				"box": {
					"id": "shcut-pack",
					"maxclass": "newobj",
					"text": "pack 0. 150",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						200.0,
						1230.0,
						77.0,
						22.0
					],
					"outlettype": [
						""
					]
				}
			},
			{
				"box": {
					"id": "shcut-line",
					"maxclass": "newobj",
					"text": "line~ 6000.",
					"numinlets": 2,
					"numoutlets": 2,
					"patching_rect": [
						200.0,
						1270.0,
						77.0,
						22.0
					],
					"outlettype": [
						"signal",
						"bang"
					]
				}
			},
			{
				"box": {
					"id": "shfL",
					"maxclass": "newobj",
					"text": "onepole~ 6000",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						400.0,
						1260.0,
						91.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "shfR",
					"maxclass": "newobj",
					"text": "onepole~ 6000",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						560.0,
						1260.0,
						91.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "tanhL",
					"maxclass": "newobj",
					"text": "tanh~",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						400.0,
						1300.0,
						45.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "tanhR",
					"maxclass": "newobj",
					"text": "tanh~",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						560.0,
						1300.0,
						45.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "shadow-sig",
					"maxclass": "newobj",
					"text": "sig~ 0.",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						760.0,
						950.0,
						49.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "shadow-level-mul",
					"maxclass": "newobj",
					"text": "*~",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						760.0,
						1030.0,
						45.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "shadow-bal-mul",
					"maxclass": "newobj",
					"text": "*~",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						760.0,
						1070.0,
						45.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "shadow-applyL",
					"maxclass": "newobj",
					"text": "*~",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						760.0,
						1110.0,
						45.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "shadow-applyR",
					"maxclass": "newobj",
					"text": "*~",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						760.0,
						1150.0,
						45.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "wetL",
					"maxclass": "newobj",
					"text": "+~",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						400.0,
						1360.0,
						45.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "wetR",
					"maxclass": "newobj",
					"text": "+~",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						560.0,
						1360.0,
						45.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "wet-gainL",
					"maxclass": "newobj",
					"text": "*~",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						400.0,
						1400.0,
						45.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "wet-gainR",
					"maxclass": "newobj",
					"text": "*~",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						560.0,
						1400.0,
						45.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "dry-gainL",
					"maxclass": "newobj",
					"text": "*~",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						100.0,
						1400.0,
						45.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "dry-gainR",
					"maxclass": "newobj",
					"text": "*~",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						220.0,
						1400.0,
						45.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "mixL",
					"maxclass": "newobj",
					"text": "+~",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						400.0,
						1440.0,
						45.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "mixR",
					"maxclass": "newobj",
					"text": "+~",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						560.0,
						1440.0,
						45.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "masterL",
					"maxclass": "newobj",
					"text": "*~",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						400.0,
						1480.0,
						45.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "masterR",
					"maxclass": "newobj",
					"text": "*~",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						560.0,
						1480.0,
						45.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "clipL",
					"maxclass": "newobj",
					"text": "clip~ -0.9 0.9",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						400.0,
						1520.0,
						98.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "clipR",
					"maxclass": "newobj",
					"text": "clip~ -0.9 0.9",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						560.0,
						1520.0,
						98.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "drift-scale",
					"maxclass": "newobj",
					"text": "scale 0. 1. 0. 1.5",
					"numinlets": 6,
					"numoutlets": 1,
					"patching_rect": [
						700.0,
						1360.0,
						126.0,
						22.0
					],
					"outlettype": [
						""
					]
				}
			},
			{
				"box": {
					"id": "drift-pack",
					"maxclass": "newobj",
					"text": "pack 0. 500",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						700.0,
						1400.0,
						77.0,
						22.0
					],
					"outlettype": [
						""
					]
				}
			},
			{
				"box": {
					"id": "drift-line",
					"maxclass": "newobj",
					"text": "line~ 0.",
					"numinlets": 2,
					"numoutlets": 2,
					"patching_rect": [
						700.0,
						1440.0,
						56.0,
						22.0
					],
					"outlettype": [
						"signal",
						"bang"
					]
				}
			},
			{
				"box": {
					"id": "lfo",
					"maxclass": "newobj",
					"text": "cycle~ 0.06",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						700.0,
						1480.0,
						77.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			},
			{
				"box": {
					"id": "drift-mul",
					"maxclass": "newobj",
					"text": "*~",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						700.0,
						1520.0,
						45.0,
						22.0
					],
					"outlettype": [
						"signal"
					]
				}
			}
		],
		"lines": [
			{
				"patchline": {
					"source": [
						"udp",
						0
					],
					"destination": [
						"rt",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"udp",
						0
					],
					"destination": [
						"wd-trig",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"lb",
						0
					],
					"destination": [
						"wd-metro",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"lb",
						0
					],
					"destination": [
						"msg-lost",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"wd-trig",
						0
					],
					"destination": [
						"wd-timer",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"wd-metro",
						0
					],
					"destination": [
						"wd-timer",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"wd-timer",
						0
					],
					"destination": [
						"wd-gt",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"wd-gt",
						0
					],
					"destination": [
						"wd-sel",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"wd-sel",
						0
					],
					"destination": [
						"msg-lost",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"wd-trig",
						0
					],
					"destination": [
						"msg-alive",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"msg-lost",
						0
					],
					"destination": [
						"gate-store",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"msg-alive",
						0
					],
					"destination": [
						"gate-store",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"gate-store",
						0
					],
					"destination": [
						"status",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"gate-store",
						0
					],
					"destination": [
						"dw-mul",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"gate-store",
						0
					],
					"destination": [
						"gate-remit",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"gate-remit",
						0
					],
					"destination": [
						"dw-store",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"rt",
						15
					],
					"destination": [
						"dw-store",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"dw-store",
						0
					],
					"destination": [
						"dw-mul",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"dw-mul",
						0
					],
					"destination": [
						"wet-pack",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"wet-pack",
						0
					],
					"destination": [
						"wet-line",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"dw-mul",
						0
					],
					"destination": [
						"dry-scale",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"dry-scale",
						0
					],
					"destination": [
						"dry-pack",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"dry-pack",
						0
					],
					"destination": [
						"dry-line",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"rt",
						9
					],
					"destination": [
						"vc-sel",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"vc-sel",
						0
					],
					"destination": [
						"vc-msg-0",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"vc-msg-0",
						0
					],
					"destination": [
						"poly",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"vc-sel",
						1
					],
					"destination": [
						"vc-msg-1",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"vc-msg-1",
						0
					],
					"destination": [
						"poly",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"vc-sel",
						2
					],
					"destination": [
						"vc-msg-2",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"vc-msg-2",
						0
					],
					"destination": [
						"poly",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"vc-sel",
						3
					],
					"destination": [
						"vc-msg-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"vc-msg-3",
						0
					],
					"destination": [
						"poly",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"vc-sel",
						4
					],
					"destination": [
						"vc-msg-4",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"vc-msg-4",
						0
					],
					"destination": [
						"poly",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"vc-sel",
						5
					],
					"destination": [
						"vc-msg-5",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"vc-msg-5",
						0
					],
					"destination": [
						"poly",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"vc-sel",
						6
					],
					"destination": [
						"vc-msg-6",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"vc-msg-6",
						0
					],
					"destination": [
						"poly",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"vc-sel",
						7
					],
					"destination": [
						"vc-msg-7",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"vc-msg-7",
						0
					],
					"destination": [
						"poly",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"vc-sel",
						8
					],
					"destination": [
						"vc-msg-8",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"vc-msg-8",
						0
					],
					"destination": [
						"poly",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"rt",
						10
					],
					"destination": [
						"bright-scale",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"bright-scale",
						0
					],
					"destination": [
						"bright-pack",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"bright-pack",
						0
					],
					"destination": [
						"bright-line",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"poly",
						0
					],
					"destination": [
						"voice-filt",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"bright-line",
						0
					],
					"destination": [
						"voice-filt",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"rt",
						11
					],
					"destination": [
						"art-gt",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"art-gt",
						0
					],
					"destination": [
						"art-sel",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"art-sel",
						0
					],
					"destination": [
						"art-msg",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"art-msg",
						0
					],
					"destination": [
						"art-line",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"ping-noise",
						0
					],
					"destination": [
						"ping-filt",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"ping-filt",
						0
					],
					"destination": [
						"ping-env-mul",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"art-line",
						0
					],
					"destination": [
						"ping-env-mul",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"ping-env-mul",
						0
					],
					"destination": [
						"ping-gain",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"voice-filt",
						0
					],
					"destination": [
						"voice-sum",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"ping-gain",
						0
					],
					"destination": [
						"voice-sum",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"rt",
						14
					],
					"destination": [
						"vb-scale",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"vb-scale",
						0
					],
					"destination": [
						"sb-scale",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"vb-scale",
						0
					],
					"destination": [
						"vb-sig",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"sb-scale",
						0
					],
					"destination": [
						"sb-sig",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"dial-voice",
						0
					],
					"destination": [
						"vl-sig",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"dial-shadow",
						0
					],
					"destination": [
						"sl-sig",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"dial-master",
						0
					],
					"destination": [
						"master-sig",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"vb-sig",
						0
					],
					"destination": [
						"voice-gain-mul",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"vl-sig",
						0
					],
					"destination": [
						"voice-gain-mul",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"voice-sum",
						0
					],
					"destination": [
						"voice-gain-apply",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"voice-gain-mul",
						0
					],
					"destination": [
						"voice-gain-apply",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"ltd",
						0
					],
					"destination": [
						"dial-voice",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"ltd",
						0
					],
					"destination": [
						"dial-shadow",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"ltd",
						0
					],
					"destination": [
						"dial-master",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"ltd",
						0
					],
					"destination": [
						"dial-sens",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"dial-sens",
						0
					],
					"destination": [
						"sens-prepend",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"sens-prepend",
						0
					],
					"destination": [
						"sens-send",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"rt",
						12
					],
					"destination": [
						"drive-scale",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"drive-scale",
						0
					],
					"destination": [
						"drive-pack",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"drive-pack",
						0
					],
					"destination": [
						"drive-line",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"plug",
						0
					],
					"destination": [
						"odL",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"plug",
						1
					],
					"destination": [
						"odR",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"drive-line",
						0
					],
					"destination": [
						"odL",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"drive-line",
						0
					],
					"destination": [
						"odR",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"rt",
						13
					],
					"destination": [
						"combd-scale",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"combd-scale",
						0
					],
					"destination": [
						"combd-pack",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"combd-pack",
						0
					],
					"destination": [
						"combd-line",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"rt",
						13
					],
					"destination": [
						"combf-scale",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"combf-scale",
						0
					],
					"destination": [
						"combf-pack",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"combf-pack",
						0
					],
					"destination": [
						"combf-line",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"odL",
						0
					],
					"destination": [
						"combL",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"odR",
						0
					],
					"destination": [
						"combR",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"combd-line",
						0
					],
					"destination": [
						"combL",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"combd-line",
						0
					],
					"destination": [
						"combR",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"combf-line",
						0
					],
					"destination": [
						"combL",
						4
					]
				}
			},
			{
				"patchline": {
					"source": [
						"combf-line",
						0
					],
					"destination": [
						"combR",
						4
					]
				}
			},
			{
				"patchline": {
					"source": [
						"rt",
						13
					],
					"destination": [
						"shcut-scale",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"shcut-scale",
						0
					],
					"destination": [
						"shcut-pack",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"shcut-pack",
						0
					],
					"destination": [
						"shcut-line",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"combL",
						0
					],
					"destination": [
						"shfL",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"combR",
						0
					],
					"destination": [
						"shfR",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"shcut-line",
						0
					],
					"destination": [
						"shfL",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"shcut-line",
						0
					],
					"destination": [
						"shfR",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"shfL",
						0
					],
					"destination": [
						"tanhL",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"shfR",
						0
					],
					"destination": [
						"tanhR",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"rt",
						12
					],
					"destination": [
						"shadow-sig",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"shadow-sig",
						0
					],
					"destination": [
						"shadow-level-mul",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"sl-sig",
						0
					],
					"destination": [
						"shadow-level-mul",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"shadow-level-mul",
						0
					],
					"destination": [
						"shadow-bal-mul",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"sb-sig",
						0
					],
					"destination": [
						"shadow-bal-mul",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"tanhL",
						0
					],
					"destination": [
						"shadow-applyL",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"shadow-bal-mul",
						0
					],
					"destination": [
						"shadow-applyL",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"tanhR",
						0
					],
					"destination": [
						"shadow-applyR",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"shadow-bal-mul",
						0
					],
					"destination": [
						"shadow-applyR",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"shadow-applyL",
						0
					],
					"destination": [
						"wetL",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"voice-gain-apply",
						0
					],
					"destination": [
						"wetL",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"shadow-applyR",
						0
					],
					"destination": [
						"wetR",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"voice-gain-apply",
						0
					],
					"destination": [
						"wetR",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"wetL",
						0
					],
					"destination": [
						"wet-gainL",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"wet-line",
						0
					],
					"destination": [
						"wet-gainL",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"wetR",
						0
					],
					"destination": [
						"wet-gainR",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"wet-line",
						0
					],
					"destination": [
						"wet-gainR",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"plug",
						0
					],
					"destination": [
						"dry-gainL",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"dry-line",
						0
					],
					"destination": [
						"dry-gainL",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"plug",
						1
					],
					"destination": [
						"dry-gainR",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"dry-line",
						0
					],
					"destination": [
						"dry-gainR",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"dry-gainL",
						0
					],
					"destination": [
						"mixL",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"wet-gainL",
						0
					],
					"destination": [
						"mixL",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"dry-gainR",
						0
					],
					"destination": [
						"mixR",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"wet-gainR",
						0
					],
					"destination": [
						"mixR",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"mixL",
						0
					],
					"destination": [
						"masterL",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"master-sig",
						0
					],
					"destination": [
						"masterL",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"mixR",
						0
					],
					"destination": [
						"masterR",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"master-sig",
						0
					],
					"destination": [
						"masterR",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"masterL",
						0
					],
					"destination": [
						"clipL",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"masterR",
						0
					],
					"destination": [
						"clipR",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"clipL",
						0
					],
					"destination": [
						"plugout",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"clipR",
						0
					],
					"destination": [
						"plugout",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"rt",
						4
					],
					"destination": [
						"drift-scale",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"drift-scale",
						0
					],
					"destination": [
						"drift-pack",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"drift-pack",
						0
					],
					"destination": [
						"drift-line",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"lfo",
						0
					],
					"destination": [
						"drift-mul",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"drift-line",
						0
					],
					"destination": [
						"drift-mul",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"drift-mul",
						0
					],
					"destination": [
						"poly",
						1
					]
				}
			}
		]
	}
}
