{
	"patcher": {
		"patching_rect": [
			0.0,
			0.0,
			1200.0,
			1620.0
		],
		"description": "The Choir \u2014 one poly~ voice (D minor pentatonic slot)",
		"boxes": [
			{
				"box": {
					"id": "v-title",
					"maxclass": "comment",
					"text": "The Choir \u2014 voice.maxpat\nin 1: gate 1/0   in~ 2: pitch drift (Hz)   out~ 1: audio",
					"numinlets": 1,
					"numoutlets": 0,
					"patching_rect": [
						30.0,
						10.0,
						420.0,
						34.0
					]
				}
			},
			{
				"box": {
					"id": "v-in1",
					"maxclass": "newobj",
					"text": "in 1",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						40.0,
						60.0,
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
					"id": "v-in2",
					"maxclass": "newobj",
					"text": "in~ 2",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						160.0,
						60.0,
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
					"id": "v-lb",
					"maxclass": "newobj",
					"text": "loadbang",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						40.0,
						95.0,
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
					"id": "v-this",
					"maxclass": "newobj",
					"text": "thispoly~",
					"numinlets": 1,
					"numoutlets": 3,
					"patching_rect": [
						40.0,
						130.0,
						63.0,
						22.0
					],
					"outlettype": [
						"int",
						"int",
						"int"
					]
				}
			},
			{
				"box": {
					"id": "v-notesel",
					"maxclass": "newobj",
					"text": "select 1 2 3 4 5 6 7 8",
					"numinlets": 1,
					"numoutlets": 9,
					"patching_rect": [
						40.0,
						165.0,
						154.0,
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
						""
					]
				}
			},
			{
				"box": {
					"id": "v-note1",
					"maxclass": "message",
					"text": "50",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						40.0,
						200.0,
						36.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "v-note2",
					"maxclass": "message",
					"text": "53",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						118.0,
						200.0,
						36.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "v-note3",
					"maxclass": "message",
					"text": "55",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						196.0,
						200.0,
						36.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "v-note4",
					"maxclass": "message",
					"text": "57",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						274.0,
						200.0,
						36.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "v-note5",
					"maxclass": "message",
					"text": "60",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						352.0,
						200.0,
						36.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "v-note6",
					"maxclass": "message",
					"text": "62",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						430.0,
						200.0,
						36.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "v-note7",
					"maxclass": "message",
					"text": "65",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						508.0,
						200.0,
						36.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "v-note8",
					"maxclass": "message",
					"text": "67",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						586.0,
						200.0,
						36.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "v-mtof",
					"maxclass": "newobj",
					"text": "mtof",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						40.0,
						235.0,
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
					"id": "v-sig",
					"maxclass": "newobj",
					"text": "sig~",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						40.0,
						270.0,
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
					"id": "v-driftadd",
					"maxclass": "newobj",
					"text": "+~",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						40.0,
						305.0,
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
					"id": "v-detune",
					"maxclass": "newobj",
					"text": "+~ 0.1",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						150.0,
						305.0,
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
					"id": "v-osc1",
					"maxclass": "newobj",
					"text": "cycle~",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						40.0,
						340.0,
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
					"id": "v-osc2",
					"maxclass": "newobj",
					"text": "cycle~",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						150.0,
						340.0,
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
					"id": "v-osum",
					"maxclass": "newobj",
					"text": "+~",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						95.0,
						380.0,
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
					"id": "v-gatesel",
					"maxclass": "newobj",
					"text": "select 1 0",
					"numinlets": 1,
					"numoutlets": 3,
					"patching_rect": [
						360.0,
						60.0,
						70.0,
						22.0
					],
					"outlettype": [
						"bang",
						"bang",
						""
					]
				}
			},
			{
				"box": {
					"id": "v-attack",
					"maxclass": "message",
					"text": "1 2500",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						360.0,
						100.0,
						80.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "v-release",
					"maxclass": "message",
					"text": "0 5000",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						460.0,
						100.0,
						80.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "v-env",
					"maxclass": "newobj",
					"text": "line~ 0",
					"numinlets": 2,
					"numoutlets": 2,
					"patching_rect": [
						360.0,
						140.0,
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
					"id": "v-envmul",
					"maxclass": "newobj",
					"text": "*~",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						95.0,
						420.0,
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
					"id": "v-gain",
					"maxclass": "newobj",
					"text": "*~ 0.1",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						95.0,
						460.0,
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
					"id": "v-out",
					"maxclass": "newobj",
					"text": "out~ 1",
					"numinlets": 1,
					"numoutlets": 0,
					"patching_rect": [
						95.0,
						500.0,
						45.0,
						22.0
					]
				}
			}
		],
		"lines": [
			{
				"patchline": {
					"source": [
						"v-lb",
						0
					],
					"destination": [
						"v-this",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-this",
						0
					],
					"destination": [
						"v-notesel",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-notesel",
						0
					],
					"destination": [
						"v-note1",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-note1",
						0
					],
					"destination": [
						"v-mtof",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-notesel",
						1
					],
					"destination": [
						"v-note2",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-note2",
						0
					],
					"destination": [
						"v-mtof",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-notesel",
						2
					],
					"destination": [
						"v-note3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-note3",
						0
					],
					"destination": [
						"v-mtof",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-notesel",
						3
					],
					"destination": [
						"v-note4",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-note4",
						0
					],
					"destination": [
						"v-mtof",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-notesel",
						4
					],
					"destination": [
						"v-note5",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-note5",
						0
					],
					"destination": [
						"v-mtof",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-notesel",
						5
					],
					"destination": [
						"v-note6",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-note6",
						0
					],
					"destination": [
						"v-mtof",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-notesel",
						6
					],
					"destination": [
						"v-note7",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-note7",
						0
					],
					"destination": [
						"v-mtof",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-notesel",
						7
					],
					"destination": [
						"v-note8",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-note8",
						0
					],
					"destination": [
						"v-mtof",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-mtof",
						0
					],
					"destination": [
						"v-sig",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-sig",
						0
					],
					"destination": [
						"v-driftadd",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-in2",
						0
					],
					"destination": [
						"v-driftadd",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-driftadd",
						0
					],
					"destination": [
						"v-osc1",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-driftadd",
						0
					],
					"destination": [
						"v-detune",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-detune",
						0
					],
					"destination": [
						"v-osc2",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-osc1",
						0
					],
					"destination": [
						"v-osum",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-osc2",
						0
					],
					"destination": [
						"v-osum",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-in1",
						0
					],
					"destination": [
						"v-gatesel",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-gatesel",
						0
					],
					"destination": [
						"v-attack",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-gatesel",
						1
					],
					"destination": [
						"v-release",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-attack",
						0
					],
					"destination": [
						"v-env",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-release",
						0
					],
					"destination": [
						"v-env",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-osum",
						0
					],
					"destination": [
						"v-envmul",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-env",
						0
					],
					"destination": [
						"v-envmul",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-envmul",
						0
					],
					"destination": [
						"v-gain",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"v-gain",
						0
					],
					"destination": [
						"v-out",
						0
					]
				}
			}
		]
	}
}
