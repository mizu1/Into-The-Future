"""One-time technology milestone events on machine thinking, the internet and AI mathematics."""


def generate(emit, section, one, label, out):
    out['events/itf_ai_events.txt'] = '''namespace = itf_ai_events

itf_ai_events.1 = {
	type = country_event
	placement = ROOT
	title = itf_ai_events.1.t
	desc = itf_ai_events.1.d
	duration = 3
	event_image = { video = "asia_politician_parliament_motion" }
	icon = "gfx/interface/icons/event_icons/event_newspaper.dds"

	trigger = {
		has_technology_researched = itf_foundation_model
	}

	option = {
		name = itf_ai_events.1.a
		hidden_effect = {
			set_variable = { name = itf_ai_machine_think_stance value = 1 }
		}
		ai_chance = { base = 50 }
	}
	option = {
		name = itf_ai_events.1.b
		default_option = yes
		hidden_effect = {
			set_variable = { name = itf_ai_machine_think_stance value = 2 }
		}
		ai_chance = { base = 50 }
	}
}

itf_ai_events.2 = {
	type = country_event
	placement = ROOT
	title = itf_ai_events.2.t
	desc = itf_ai_events.2.d
	duration = 3
	event_image = { video = "asia_politician_parliament_motion" }
	icon = "gfx/interface/icons/event_icons/event_newspaper.dds"

	trigger = {
		has_technology_researched = itf_internet
	}

	option = {
		name = itf_ai_events.2.a
		hidden_effect = {
			set_variable = { name = itf_ai_open_net_stance value = 1 }
		}
		ai_chance = { base = 50 }
	}
	option = {
		name = itf_ai_events.2.b
		default_option = yes
		hidden_effect = {
			set_variable = { name = itf_ai_open_net_stance value = 2 }
		}
		ai_chance = { base = 50 }
	}
}

itf_ai_events.3 = {
	type = country_event
	placement = ROOT
	title = itf_ai_events.3.t
	desc = itf_ai_events.3.d
	duration = 3
	event_image = { video = "asia_politician_parliament_motion" }
	icon = "gfx/interface/icons/event_icons/event_newspaper.dds"

	trigger = {
		has_technology_researched = itf_autonomous_science
	}

	option = {
		name = itf_ai_events.3.a
		hidden_effect = {
			set_variable = { name = itf_ai_math_knowledge_stance value = 1 }
		}
		ai_chance = { base = 50 }
	}
	option = {
		name = itf_ai_events.3.b
		default_option = yes
		hidden_effect = {
			set_variable = { name = itf_ai_math_knowledge_stance value = 2 }
		}
		ai_chance = { base = 50 }
	}
}

itf_ai_events.4 = {
	type = country_event
	placement = ROOT
	title = itf_ai_events.4.t
	desc = itf_ai_events.4.d
	duration = 3
	event_image = { video = "asia_politician_parliament_motion" }
	icon = "gfx/interface/icons/event_icons/event_newspaper.dds"

	trigger = {
		has_technology_researched = itf_autonomous_science
		has_technology_researched = itf_general_robot
	}

	option = {
		name = itf_ai_events.4.a
		default_option = yes
		custom_tooltip = itf_ai_events.4.a_tt
		hidden_effect = {
			add_modifier = { name = itf_ai_unmanned_lab days = 1825 }
		}
	}
}

itf_ai_events.5 = {
	type = country_event
	placement = ROOT
	title = itf_ai_events.5.t
	desc = itf_ai_events.5.d
	duration = 3
	event_image = { video = "asia_politician_parliament_motion" }
	icon = "gfx/interface/icons/event_icons/event_newspaper.dds"

	trigger = {
		has_technology_researched = itf_autonomous_science
		has_technology_researched = itf_knowledge
	}

	option = {
		name = itf_ai_events.5.a
		hidden_effect = {
			set_variable = { name = itf_ai_library_stance value = 1 }
		}
		ai_chance = { base = 50 }
	}
	option = {
		name = itf_ai_events.5.b
		default_option = yes
		hidden_effect = {
			set_variable = { name = itf_ai_library_stance value = 2 }
		}
		ai_chance = { base = 50 }
	}
}

itf_ai_events.6 = {
	type = country_event
	placement = ROOT
	title = itf_ai_events.6.t
	desc = itf_ai_events.6.d
	duration = 3
	event_image = { video = "asia_politician_parliament_motion" }
	icon = "gfx/interface/icons/event_icons/event_newspaper.dds"

	trigger = {
		has_technology_researched = itf_general_robot
	}

	option = {
		name = itf_ai_events.6.a
		default_option = yes
		custom_tooltip = itf_ai_events.6.a_tt
		hidden_effect = {
			add_modifier = { name = itf_ai_embodied_robot days = 1825 }
		}
	}
}

itf_ai_events.7 = {
	type = country_event
	placement = ROOT
	title = itf_ai_events.7.t
	desc = itf_ai_events.7.d
	duration = 3
	event_image = { video = "asia_politician_parliament_motion" }
	icon = "gfx/interface/icons/event_icons/event_newspaper.dds"

	trigger = {
		has_technology_researched = itf_foundation_model
		has_technology_researched = itf_cloud
	}

	option = {
		name = itf_ai_events.7.a
		custom_tooltip = itf_ai_events.7.a_tt
		hidden_effect = {
			set_variable = { name = itf_ai_abundant_intel_stance value = 1 }
			add_modifier = { name = itf_ai_abundant_intelligence days = 1825 }
		}
		ai_chance = { base = 50 }
	}
	option = {
		name = itf_ai_events.7.b
		default_option = yes
		custom_tooltip = itf_ai_events.7.b_tt
		hidden_effect = {
			set_variable = { name = itf_ai_abundant_intel_stance value = 2 }
			add_modifier = { name = itf_ai_abundant_intelligence days = 1825 }
		}
		ai_chance = { base = 50 }
	}
}

itf_ai_events.8 = {
	type = country_event
	placement = ROOT
	title = itf_ai_events.8.t
	desc = itf_ai_events.8.d
	duration = 3
	event_image = { video = "asia_politician_parliament_motion" }
	icon = "gfx/interface/icons/event_icons/event_newspaper.dds"

	trigger = {
		has_technology_researched = itf_autonomous_compute
		has_technology_researched = itf_foundation_model
	}

	option = {
		name = itf_ai_events.8.a
		custom_tooltip = itf_ai_events.8.a_tt
		hidden_effect = {
			if = {
				limit = { NOT = { has_technology_researched = itf_agi } }
				add_technology_progress = { progress = 5000 technology = itf_agi }
			}
		}
		ai_chance = { base = 50 }
	}
	option = {
		name = itf_ai_events.8.b
		custom_tooltip = itf_ai_events.8.b_tt
		hidden_effect = {
			if = {
				limit = { NOT = { has_technology_researched = itf_ai_safety } }
				add_technology_progress = { progress = 5000 technology = itf_ai_safety }
			}
			else = {
				add_modifier = { name = itf_ai_governance_ready days = 1825 }
			}
		}
		ai_chance = { base = 50 }
	}
}
'''

    emit('on_actions', '''on_acquired_technology = {
	on_actions = { itf_ai_events_acquired }
}

itf_ai_events_acquired = {
	trigger = {
		OR = {
			has_technology_researched = itf_foundation_model
			has_technology_researched = itf_internet
			has_technology_researched = itf_autonomous_science
			has_technology_researched = itf_general_robot
			has_technology_researched = itf_knowledge
			has_technology_researched = itf_cloud
			has_technology_researched = itf_autonomous_compute
		}
	}
	effect = {
		if = {
			limit = {
				has_technology_researched = itf_foundation_model
				NOT = { has_variable = itf_ai_events_machine_think_seen }
			}
			set_variable = itf_ai_events_machine_think_seen
			trigger_event = { id = itf_ai_events.1 days = 1 }
		}
		if = {
			limit = {
				has_technology_researched = itf_internet
				NOT = { has_variable = itf_ai_events_open_net_seen }
			}
			set_variable = itf_ai_events_open_net_seen
			trigger_event = { id = itf_ai_events.2 days = 1 }
		}
		if = {
			limit = {
				has_technology_researched = itf_autonomous_science
				NOT = { has_variable = itf_ai_events_math_knowledge_seen }
			}
			set_variable = itf_ai_events_math_knowledge_seen
			trigger_event = { id = itf_ai_events.3 days = 1 }
		}
		if = {
			limit = {
				has_technology_researched = itf_autonomous_science
				has_technology_researched = itf_general_robot
				NOT = { has_variable = itf_ai_events_unmanned_lab_seen }
			}
			set_variable = itf_ai_events_unmanned_lab_seen
			trigger_event = { id = itf_ai_events.4 days = 14 }
		}
		if = {
			limit = {
				has_technology_researched = itf_autonomous_science
				has_technology_researched = itf_knowledge
				NOT = { has_variable = itf_ai_events_library_seen }
			}
			set_variable = itf_ai_events_library_seen
			trigger_event = { id = itf_ai_events.5 days = 7 }
		}
		if = {
			limit = {
				has_technology_researched = itf_general_robot
				NOT = { has_variable = itf_ai_events_embodied_robot_seen }
			}
			set_variable = itf_ai_events_embodied_robot_seen
			trigger_event = { id = itf_ai_events.6 days = 1 }
		}
		if = {
			limit = {
				has_technology_researched = itf_foundation_model
				has_technology_researched = itf_cloud
				NOT = { has_variable = itf_ai_events_abundant_intelligence_seen }
			}
			set_variable = itf_ai_events_abundant_intelligence_seen
			trigger_event = { id = itf_ai_events.7 days = 1 }
		}
		if = {
			limit = {
				has_technology_researched = itf_autonomous_compute
				has_technology_researched = itf_foundation_model
				NOT = { has_variable = itf_ai_events_singularity_seen }
			}
			set_variable = itf_ai_events_singularity_seen
			trigger_event = { id = itf_ai_events.8 days = 1 }
		}
	}
}
''', 'zz_itf_ai_events')

    emit('static_modifiers', '''itf_ai_unmanned_lab = {
	icon = "gfx/interface/icons/timed_modifier_icons/modifier_statue_positive.dds"
	country_tech_research_speed_mult = 0.05
}
itf_ai_embodied_robot = {
	icon = "gfx/interface/icons/timed_modifier_icons/modifier_statue_positive.dds"
	building_throughput_add = 0.03
}
itf_ai_abundant_intelligence = {
	icon = "gfx/interface/icons/timed_modifier_icons/modifier_statue_positive.dds"
	state_pop_qualifications_mult = 0.05
}
itf_ai_governance_ready = {
	icon = "gfx/interface/icons/timed_modifier_icons/modifier_statue_positive.dds"
	country_bureaucracy_mult = 0.03
	country_legitimacy_base_add = 5
}
''', 'zz_itf_ai_events')

    label('itf_ai_events.1.t', '机器会思考吗？', 'Can Machines Think?')
    label(
        'itf_ai_events.1.d',
        '数十年前，人们还在争论机器能否模仿人类的思维。而如今，人工智能已经能够独立编写程序、提出假说、制定计划，甚至对自身的推理过程进行反思。\n\n'
        '一些学者认为，机器所表现出的智能不过是复杂计算所产生的表象，它们并不真正理解自己正在做什么。另一些学者则反问，人类的思维是否也不过是另一种物质结构中的信息处理过程？\n\n'
        '随着人工智能在越来越多的认知任务中超越人类，这场争论已经不再局限于哲学家的书房。\n\n'
        '或许，问题早已不是机器能否像人类一样思考，而是人类为何坚持认为只有自己才会思考。',
        'Decades ago, people debated whether machines could imitate human thought. Now AI can independently write programs, propose hypotheses, make plans, and even reflect on its own reasoning.\n\n'
        'Some scholars argue that the intelligence machines display is merely an appearance produced by complex computation; they do not truly understand what they are doing. Others ask in return whether human thought is also nothing more than information processing in another material structure.\n\n'
        'As AI surpasses humans in more cognitive tasks, this debate has left the philosopher\'s study.\n\n'
        'Perhaps the question is no longer whether machines can think like humans, but why humans insist that only they can think.',
    )
    label('itf_ai_events.1.a', '智能并非血肉之躯的特权。', 'Intelligence is not a privilege of flesh and blood.')
    label('itf_ai_events.1.b', '模仿思考与真正思考仍有区别。', 'Imitating thought is still different from truly thinking.')

    label('itf_ai_events.2.t', '无远弗届', 'Beyond All Distance')
    label(
        'itf_ai_events.2.d',
        '随着互联网基础设施的普及，信息第一次得以近乎即时地跨越地理与政治边界。\n\n'
        '远隔重洋的人们能够在同一时间讨论相同的问题，学者能够查阅过去难以获取的研究资料，企业也得以在全球范围内协调生产与贸易。\n\n'
        '乐观主义者宣称，无知与偏见终将在信息的自由流动中消失。然而，人们很快发现，谣言与仇恨的传播速度并不比知识更慢，而获取信息的便利也并不意味着理解能力的提高。\n\n'
        '人类建立了一张连接世界的网络，却尚未决定应当用它连接什么。',
        'With the spread of internet infrastructure, information crossed geographic and political borders almost instantly for the first time.\n\n'
        'People oceans apart could discuss the same question at the same moment; scholars could consult research materials once hard to obtain; firms could coordinate production and trade worldwide.\n\n'
        'Optimists declared that ignorance and prejudice would vanish in the free flow of information. Yet people soon found that rumors and hatred spread no slower than knowledge, and easy access to information did not mean greater understanding.\n\n'
        'Humanity built a network connecting the world, but has yet to decide what to connect through it.',
    )
    label('itf_ai_events.2.a', '距离已不再是思想的障碍。', 'Distance is no longer an obstacle to ideas.')
    label('itf_ai_events.2.b', '我们打开了一扇无法关闭的窗户。', 'We opened a window that cannot be closed.')

    label('itf_ai_events.3.t', '数学家的黄昏', 'The Twilight of Mathematicians')
    label(
        'itf_ai_events.3.d',
        '一套人工智能研究系统成功证明了一个困扰数学界数代人的著名猜想。\n\n'
        '经过形式化验证与多家研究机构的独立审查，证明的正确性得到了确认。然而，其中使用的部分数学构造极为陌生，即便是该领域最杰出的学者，也需要耗费大量时间才能理解其背后的思想。\n\n'
        '数学家们第一次如此清晰地意识到，验证一个结论的正确性与发现这个结论，可能是两种难度截然不同的工作。\n\n'
        '有人将这一成果视为人类理性的伟大胜利，也有人认为，人类正在失去对自身知识边界的定义权。',
        'An AI research system has proved a famous conjecture that troubled mathematics for generations.\n\n'
        'After formal verification and independent review by several research institutions, the proof\'s correctness was confirmed. Yet some of the mathematical constructions it uses are so unfamiliar that even the most eminent scholars in the field will need a great deal of time to understand the ideas behind them.\n\n'
        'For the first time, mathematicians clearly realized that verifying the correctness of a conclusion and discovering it may be two tasks of vastly different difficulty.\n\n'
        'Some hail the result as a great triumph of human reason; others believe humanity is losing the power to define the boundaries of its own knowledge.',
    )
    label('itf_ai_events.3.a', '真理并不在乎发现它的是谁。', 'Truth does not care who discovers it.')
    label('itf_ai_events.3.b', '如果我们无法理解答案，那还能称之为我们的知识吗？', 'If we cannot understand the answer, can we still call it our knowledge?')

    label('itf_ai_events.4.t', '无人实验室', 'The Unmanned Laboratory')
    label(
        'itf_ai_events.4.d',
        '一座高度自动化的科研设施正式投入运行。\n\n'
        '从提出研究假说、设计实验，到调配试剂、操作仪器和分析数据，整个科研流程均可在极少的人类干预下完成。实验室昼夜不停地运转，并根据实验结果实时调整后续研究方向。\n\n'
        '过去需要一个研究团队耗费数月完成的工作，如今可以由数百条并行实验管线同时进行。\n\n'
        '曾经限制科学发展的，是人类提出问题与验证假说的速度。而现在，电力、算力、实验材料与物理世界本身，正在成为新的限制因素。',
        'A highly automated research facility has officially begun operation.\n\n'
        'From proposing research hypotheses and designing experiments to preparing reagents, operating instruments and analyzing data, the entire research process can be completed with minimal human intervention. The laboratory runs day and night and adjusts its next research directions in real time based on experimental results.\n\n'
        'Work that once took a research team months can now be carried out simultaneously along hundreds of parallel experimental pipelines.\n\n'
        'What once limited scientific progress was the speed at which humans could pose questions and test hypotheses. Now electricity, computing power, experimental materials and the physical world itself are becoming the new constraints.',
    )
    label('itf_ai_events.4.a', '科学不再需要休息。', 'Science no longer needs rest.')
    label('itf_ai_events.4.a_tt', '科研速度 +5%（5 年）。', 'Research speed +5% (5 years).')

    label('itf_ai_events.5.t', '无人能够读完的图书馆', 'The Library No One Can Read')
    label(
        'itf_ai_events.5.d',
        '人工智能生成的科研成果数量正在以前所未有的速度增长。\n\n'
        '大量经过验证的数学定理、材料设计与工程方案被不断收入公共知识库。然而，人类研究者已经无法阅读其中绝大部分内容，更遑论将其纳入现有的教育体系。\n\n'
        '为了理解人工智能产生的知识，人们不得不借助另一套人工智能系统进行筛选、解释与归纳。\n\n'
        '知识的积累从未如此迅速，个体所能掌握的知识占全部知识的比例却从未如此渺小。\n\n'
        '人类曾经担忧知识会随着文明的衰亡而消失。如今，他们开始担忧文明会被自身产生的知识所淹没。',
        'The volume of research output generated by artificial intelligence is growing at an unprecedented rate.\n\n'
        'Large numbers of verified mathematical theorems, material designs and engineering plans are continuously added to public knowledge bases. Yet human researchers can no longer read most of this material, let alone incorporate it into existing education systems.\n\n'
        'To understand the knowledge produced by AI, people have to rely on another AI system to filter, explain and summarize it.\n\n'
        'Knowledge has never accumulated so quickly, and the share of all knowledge an individual can master has never been so tiny.\n\n'
        'Humans once worried that knowledge would disappear with the fall of civilization. Now they are beginning to worry that civilization will be overwhelmed by the knowledge it produces itself.',
    )
    label('itf_ai_events.5.a', '没有人需要理解一切。', 'No one needs to understand everything.')
    label('itf_ai_events.5.b', '我们不能放弃对知识的理解。', 'We cannot give up on understanding knowledge.')

    label('itf_ai_events.6.t', '走出屏幕', 'Out of the Screen')
    label(
        'itf_ai_events.6.d',
        '新一代通用机器人已经能够在未经专门设计的环境中完成复杂的生产任务。\n\n'
        '与过去只能重复固定动作的工业机械不同，这些机器能够观察周围环境、理解任务目标，并根据实际情况调整自身行为。它们不再需要工程师为每一种工作编写独立的控制程序。\n\n'
        '人工智能曾经被困在由文字、图像与数字构成的世界中，而现在，它们开始直接改变物质世界。\n\n'
        '自动化不再局限于工厂的生产线上。任何能够被观察、理解与执行的劳动，都可能成为自动化的对象。',
        'A new generation of general-purpose robots can now complete complex production tasks in environments that were not specially designed for them.\n\n'
        'Unlike industrial machines that could only repeat fixed motions, these machines can observe their surroundings, understand task goals and adjust their behavior to actual conditions. They no longer require engineers to write separate control programs for every task.\n\n'
        'Artificial intelligence was once confined to a world made of text, images and numbers. Now it is beginning to reshape the physical world directly.\n\n'
        'Automation is no longer limited to factory production lines. Any labor that can be observed, understood and executed may become a target of automation.',
    )
    label('itf_ai_events.6.a', '思想终于拥有了双手。', 'Thought has finally been given hands.')
    label('itf_ai_events.6.a_tt', '建筑吞吐量 +3%（5 年）。', 'Building throughput +3% (5 years).')

    label('itf_ai_events.7.t', '不再稀缺的智能', 'Intelligence No Longer Scarce')
    label(
        'itf_ai_events.7.d',
        '随着人工智能推理成本的持续下降，曾经只有大型企业与国家研究机构才能获得的认知能力，开始进入普通人的日常生活。\n\n'
        '法律咨询、软件开发、工程设计与科学研究不再完全依赖经过多年专业训练的人类劳动者。获取专业知识的成本正在下降，建立在知识稀缺性之上的职业壁垒也开始松动。\n\n'
        '然而，智能的普及并未自动带来生产资料的普及。能源、算力、土地与物质生产设施依然存在明确的所有权。\n\n'
        '当智能本身不再稀缺时，社会将围绕什么重新建立财富与权力的分配体系？',
        'As the cost of AI reasoning continues to fall, cognitive abilities once available only to large corporations and national research institutions are entering ordinary daily life.\n\n'
        'Legal advice, software development, engineering design and scientific research no longer depend entirely on human workers with years of professional training. The cost of acquiring expert knowledge is falling, and the professional barriers built on the scarcity of knowledge are beginning to loosen.\n\n'
        'Yet the spread of intelligence has not automatically brought about the spread of the means of production. Energy, computing power, land and physical production facilities still have clear owners.\n\n'
        'When intelligence itself is no longer scarce, around what will society rebuild the distribution of wealth and power?',
    )
    label('itf_ai_events.7.a', '这是知识的解放。', 'This is the liberation of knowledge.')
    label('itf_ai_events.7.b', '稀缺性只是转移到了别处。', 'Scarcity has merely moved elsewhere.')
    label('itf_ai_events.7.a_tt', '人口资质增长 +5%（5 年）。', 'Population qualifications growth +5% (5 years).')
    label('itf_ai_events.7.b_tt', '人口资质增长 +5%（5 年）。', 'Population qualifications growth +5% (5 years).')

    label('itf_ai_unmanned_lab', '无人实验室', 'Unmanned Laboratory')
    label('itf_ai_unmanned_lab_desc', '科研速度 +5%。', 'Research speed +5%.')
    label('itf_ai_embodied_robot', '走出屏幕', 'Out of the Screen')
    label('itf_ai_embodied_robot_desc', '建筑吞吐量 +3%。', 'Building throughput +3%.')
    label('itf_ai_abundant_intelligence', '不再稀缺的智能', 'Abundant Intelligence')
    label('itf_ai_abundant_intelligence_desc', '人口资质增长 +5%。', 'Population qualifications growth +5%.')

    label('itf_ai_events.8.t', '奇点之前', 'Before the Singularity')
    label(
        'itf_ai_events.8.d',
        '递归自我改进已经成为国家科技体系的核心驱动力。\n\n'
        '新一代研究系统的能力增长速度，使传统的技术预测模型几乎失去意义。科研机构无法准确预测下一代系统将具备什么能力，企业也无法确定当前的技术优势能够维持多久。\n\n'
        '过去，人类通过教育、科研与代际积累推动文明进步。如今，文明开始拥有一种能够自行加速的知识生产机制。\n\n'
        '有人将其称为人类历史上最伟大的解放，也有人认为，人类正在进入一个连自身未来都无法预测的时代。\n\n'
        '无论如何，技术进步的方向已经不再完全由人类决定。',
        'Recursive self-improvement has become the core engine of the national research system.\n\n'
        'The capabilities of the new generation of research systems grow so quickly that traditional technology forecasts are losing almost all meaning. Research institutions cannot predict what the next generation will be able to do, and firms cannot tell how long their current technological advantages will last.\n\n'
        'In the past, humanity advanced through education, research and generational accumulation. Now civilization has acquired a knowledge-production mechanism that can accelerate itself.\n\n'
        'Some call it the greatest liberation in human history; others believe humanity is entering an era in which even its own future can no longer be predicted.\n\n'
        'Either way, the direction of technological progress is no longer entirely determined by human beings.',
    )
    label('itf_ai_events.8.a', '拥抱智能进化的新时代。', 'Embrace the new age of intelligent evolution.')
    label('itf_ai_events.8.a_tt', '获得「通用人工智能」5,000 科研进度。', 'Gain 5,000 research progress toward Artificial General Intelligence.')
    label('itf_ai_events.8.b', '在抵达未知之前建立新的治理体系。', 'Build a new governance system before we reach the unknown.')
    label('itf_ai_events.8.b_tt',
          '若尚未研究「AI安全治理」，获得其 5,000 科研进度；否则获得 5 年行政力 +3%、合法性 +5。',
          'If AI Safety Governance is not yet researched, gain 5,000 progress toward it; otherwise gain +3% bureaucracy and +5 legitimacy base for 5 years.')
    label('itf_ai_governance_ready', '新治理体系', 'New Governance Framework')
    label('itf_ai_governance_ready_desc', '行政力 +3%，合法性 +5。', 'Bureaucracy +3%, Legitimacy +5.')
