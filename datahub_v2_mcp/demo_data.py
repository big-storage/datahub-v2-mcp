"""Offline demo records for the keyless demo mode (trimmed live samples, 2026-12-30).

Each dataset has 1-2 real public records captured from the Data Hub v2 API so the
MCP server can demonstrate its output shape without an API key.
"""

DEMO_SAMPLES: dict[str, list[dict]] = {'cisa-kev': [{'id': 'CVE-2026-52728',
               'dataset': 'cisa-kev',
               'published_at': '2026-12-29',
               'updated_at': None,
               'title': 'pluginsGLPI GenericObject — pluginsGLPI GenericObject Improper Control of Generation of Code '
                        'Vulnerability',
               'category': 'pluginsGLPI',
               'severity_or_status': 'Ransomware: Unknown',
               'source_key': 'CVE-2026-52728',
               'archive_key': 'archives/cisa-kev/2026-12.jsonl.gz',
               'summary_short': 'pluginsGLPI GenericObject contains an improper control of generation of code '
                                'vulnerability in object-type name handling. An authenticated user with permission to '
                                'update GenericObject object types can inject PHP code into generated locale files, '
                                'leading to arbitrary code execution in the web-server context. The vulnerability has '
                                'been observed chained with a separate authorization weakness to achie…',
               'meta': {'vendor': 'pluginsGLPI',
                        'product': 'GenericObject',
                        'due': '2027-01-01',
                        'ransomware': 'Unknown',
                        'cwes': ['CWE-78', 'CWE-94'],
                        'required_action': 'Apply mitigations in accordance with vendor instructions, ensuring '
                                           'compliance with CISA’s BOD 26-04 Prioritizing Security Updates Based on '
                                           'Risk (see URL in Notes) guidance and CISA’s “Forensics Triag…'}},
              {'id': 'CVE-2026-161211',
               'dataset': 'cisa-kev',
               'published_at': '2026-12-29',
               'updated_at': None,
               'title': 'Validator Nu.Validator — Validator Nu.Validator Improper Control of Generation of Code '
                        'Vulnerability',
               'category': 'Validator',
               'severity_or_status': 'Ransomware: Unknown',
               'source_key': 'CVE-2026-161211',
               'archive_key': 'archives/cisa-kev/2026-12.jsonl.gz',
               'summary_short': 'Validator Nu.Validator contains an improper control of generation of code '
                                'vulnerability which can allow an unauthenticated remote attacker to supply a '
                                'malicious schema to an affected checker web service, which can result in arbitrary '
                                'command execution in the context of the user running the checker service.'}],
 'clinicaltrials': [{'id': 'NCT08018543',
                     'dataset': 'clinicaltrials',
                     'published_at': '2026-12-29',
                     'updated_at': '2026-12-29',
                     'title': 'Pain in Tourette Syndrome',
                     'category': 'Gilles de la Tourette Syndrome',
                     'severity_or_status': 'NOT_YET_RECRUITING',
                     'source_key': 'NCT08018543',
                     'archive_key': 'archives/clinicaltrials/2026-12.jsonl.gz',
                     'summary_short': 'Gilles de la Tourette syndrome (GTS) is a neurodevelopmental disorder with an '
                                      'onset in childhood, characterized by persistent motor and vocal tics. It '
                                      'primarily affects boys and presents with highly variable clinical '
                                      'manifestations. Although pain is common among patients with GTS, it remains '
                                      'under-assessed and is frequently overlooked in clinical management. Nearly half '
                                      'of adult patients report e…',
                     'meta': {'sponsor': 'University Hospital, Toulouse',
                              'study_type': 'OBSERVATIONAL',
                              'phases': [],
                              'conditions': ['Gilles de la Tourette Syndrome'],
                              'interventions': ['Pain questionnaires',
                                                'Quality of life questionnaire',
                                                'anxiety and depression questionnaire'],
                              'enrollment': 150,
                              'start': '2027-02-01',
                              'primary_completion': '2029-02-01',
                              'last_update': '2026-12-29'}},
                    {'id': 'NCT08018530',
                     'dataset': 'clinicaltrials',
                     'published_at': '2026-12-29',
                     'updated_at': '2026-12-29',
                     'title': 'Preserving Effective RAS Inhibition Via Stereotactic Body Radiation Therapy',
                     'category': 'PDAC',
                     'severity_or_status': 'NOT_YET_RECRUITING · PHASE1,PHASE2',
                     'source_key': 'NCT08018530',
                     'archive_key': 'archives/clinicaltrials/2026-12.jsonl.gz',
                     'summary_short': 'This phase 1/2 study will evaluate the safety of combining continuous '
                                      'daraxonrasib with repeat stereotactic body radiation therapy (SBRT) in patients '
                                      'with metastatic pancreatic ductal adenocarcinoma (PDAC). Participants will '
                                      'receive standard-of-care daraxonrasib 300 mg once daily and, if eligible at '
                                      'restaging, repeat multi-site SBRT approximately every 3 months until disease '
                                      'progression or discon…'}],
 'cpsc-recalls': [{'id': '27154',
                   'dataset': 'cpsc-recalls',
                   'published_at': '2026-12-17',
                   'updated_at': '2026-12-17',
                   'title': 'Propain Recalls Spindrift 5 AL Mountain Bicycles Due to Risk of Serious Injury or Death '
                            'from Fall Hazard',
                   'category': 'Bicycles & Accessories',
                   'severity_or_status': 'Repair',
                   'source_key': '27154',
                   'archive_key': 'archives/cpsc-recalls/2026-12.jsonl.gz',
                   'summary_short': 'This recall involves Spindrift 5 AL full-suspension mountain bicycles with '
                                    'aluminum alloy frames. The bicycles were sold in silver, lavender and green, and '
                                    'in small and medium frame sizes. The “Propain” logo appears on both sides of the '
                                    'upper portion of the down tube. The serial number is located under the frame on '
                                    'the bottom bracket. Consumers can determine whether their bicycle is affected by '
                                    'e…',
                   'meta': {'hazard': 'The recalled bicycles’ frame can develop a hairline fracture near a weld, '
                                      'causing the head tube to separate, posing a risk of serious injury or death…',
                            'products': ['Propain Spindrift 5 AL Mountain Bicycles'],
                            'units': 'About 157',
                            'manufacturer': '',
                            'country': 'Taiwan',
                            'remedy': 'Consumers should stop using the mountain bikes immediately and visit '
                                      'https://se…',
                            'options': 'Repair',
                            'upc': None}},
                  {'id': '27153',
                   'dataset': 'cpsc-recalls',
                   'published_at': '2026-12-17',
                   'updated_at': '2026-12-17',
                   'title': 'CLAM Outdoors Recalls Rechargeable Hand Warmers Due to Risk of Serious Injury or Death '
                            'from Fire and Burn Hazards',
                   'category': 'Electric Blankets/Warmers',
                   'severity_or_status': 'Refund',
                   'source_key': '27153',
                   'archive_key': 'archives/cpsc-recalls/2026-12.jsonl.gz',
                   'summary_short': 'This recall involves CLAM-branded rechargeable hand warmers. The gray with blue '
                                    'hand warmers were sold in packs of two warmers that can be magnetically joined '
                                    'together and include a charging cable. The hand warmers have a USB-C port to '
                                    'charge the built-in lithium-ion batteries in each unit. The adjustable-heat hand '
                                    'warmers have LED indicator lights on the hard plastic shell and come with a '
                                    'silico…'}],
 'eu-safety-gate': [{'id': 'SR/03947/26',
                     'dataset': 'eu-safety-gate',
                     'published_at': '2026-12-28',
                     'updated_at': None,
                     'title': 'Light projector — Starry sky decorative',
                     'category': 'Electrical appliances and equipment',
                     'severity_or_status': 'Serious risk · Environment',
                     'source_key': 'SR/03947/26',
                     'archive_key': 'archives/eu-safety-gate/2026-12.jsonl.gz',
                     'summary_short': 'The solders in the product have an excessive concentration of lead (measured '
                                      'value up to 27% by weight).Lead poses a risk to the environment. The product '
                                      'does not comply with the requirements of the Directive on the restriction of '
                                      'the use of certain hazardous substances in electrical and electronic equipment '
                                      '(RoHS 2 Directive).',
                     'meta': {'brand': '',
                              'model': 'G303',
                              'barcode': '',
                              'risk': 'Environment',
                              'level': 'Serious risk',
                              'country': 'Sweden',
                              'origin': "People's Republic of China",
                              'measures': 'Type of economic operator to whom the measure(s) were ordered: '
                                          'ImporterCategory of measure(s): Import rejected at borderDate of entry into '
                                          'force: 15/12/2026',
                              'report': 'Report-2026-51'}},
                    {'id': 'SR/03898/26',
                     'dataset': 'eu-safety-gate',
                     'published_at': '2026-12-28',
                     'updated_at': None,
                     'title': 'Fancy-dress costume — Wizard Cape',
                     'category': 'Toys',
                     'severity_or_status': 'Serious risk · Strangulation',
                     'source_key': 'SR/03898/26',
                     'archive_key': 'archives/eu-safety-gate/2026-12.jsonl.gz',
                     'summary_short': 'The costume has long cords with free ends in the neck area. These cords could '
                                      'become trapped during the child’s various activities, leading to strangulation. '
                                      'The product does not comply with the requirements of the Toy Safety Directive '
                                      'nor with the European standards EN 71-1 and EN 14682.'}],
 'federal-register': [{'id': '2026-26380',
                       'dataset': 'federal-register',
                       'published_at': '2026-12-28',
                       'updated_at': None,
                       'title': 'Promoting Technological Solutions To Combat Contraband Wireless Device Use in '
                                'Correctional Facilities',
                       'category': 'Federal Communications Commission',
                       'severity_or_status': 'Proposed Rule',
                       'source_key': '2026-26380',
                       'archive_key': 'archives/federal-register/2026-12.jsonl.gz',
                       'summary_short': 'In this document, the Federal Communications Commission (FCC or Commission) '
                                        'adopted a Fourth Notice of Proposed Rulemaking that seeks comment on a '
                                        'proposed framework to deauthorize unlicensed part 15 operations in the '
                                        'correctional facility context and on mechanisms to authorize the deployment '
                                        'of jamming solutions on unlicensed spectrum. To further develop the record, '
                                        'the Commission also seeks com…',
                       'meta': {'type': 'Proposed Rule',
                                'agencies': ['Federal Communications Commission'],
                                'citation': '91 FR 86120',
                                'action': 'Proposed rule.',
                                'docket_ids': ['GN Docket No. 13-111', 'FCC 26-80', 'FR ID 384315'],
                                'comments_close_on': '2027-02-26',
                                'effective_on': None,
                                'pages': '86120-86149'}},
                      {'id': '2026-26379',
                       'dataset': 'federal-register',
                       'published_at': '2026-12-28',
                       'updated_at': None,
                       'title': 'Agency Information Collection Activities: Proposed Collection Renewal; Comment '
                                'Request',
                       'category': 'Federal Deposit Insurance Corporation',
                       'severity_or_status': 'Notice',
                       'source_key': '2026-26379',
                       'archive_key': 'archives/federal-register/2026-12.jsonl.gz',
                       'summary_short': 'The FDIC, as part of its obligations under the Paperwork Reduction Act of '
                                        '1995, invites the general public and other Federal agencies to take this '
                                        'opportunity to comment on the request to renew the existing information '
                                        'collections described below (OMB Control No. 3064-0143;-0182;-0204). The '
                                        'notices of proposed renewal for these information collections were previously '
                                        'published in the Federal Regi…'}],
 'nvd-cve': [{'id': 'CVE-2026-93350',
              'dataset': 'nvd-cve',
              'published_at': '2026-12-29',
              'updated_at': '2026-12-29',
              'title': 'CVE-2026-93350 — Onyx before 5.0.0 contains a server-side request forgery vulnerability in the '
                       'Web Connector that allows users with connector management permission to make the server fetch '
                       'internal r…',
              'category': 'CWE-918',
              'severity_or_status': 'MEDIUM 6.8',
              'source_key': 'CVE-2026-93350',
              'archive_key': 'archives/nvd-cve/2026-12.jsonl.gz',
              'summary_short': 'Onyx before 5.0.0 contains a server-side request forgery vulnerability in the Web '
                               'Connector that allows users with connector management permission to make the server '
                               'fetch internal resources. The connector validates only the initial crawl URL against '
                               'its SSRF protection, while the HEAD and PDF download requests in _do_scrape() follow '
                               'HTTP redirects without re-validating the destination and the Pl…',
              'meta': {'cvss': 6.8,
                       'severity': 'MEDIUM',
                       'vector': 'CVSS:3.1/AV:N/AC:L/PR:H/UI:N/S:C/C:H/I:N/A:N',
                       'cvss_version': 'V31',
                       'cwe': 'CWE-918',
                       'status': 'Deferred',
                       'refs': 5}},
             {'id': 'CVE-2026-89018',
              'dataset': 'nvd-cve',
              'published_at': '2026-12-29',
              'updated_at': '2026-12-29',
              'title': 'CVE-2026-89018 — Skyline DataMiner Orchestrator contains a missing authorization vulnerability '
                       'in its deployment handling that allows attackers with access to the DataMiner NATS message bus '
                       'to execut…',
              'category': 'CWE-862',
              'severity_or_status': 'HIGH 7.7',
              'source_key': 'CVE-2026-89018',
              'archive_key': 'archives/nvd-cve/2026-12.jsonl.gz',
              'summary_short': 'Skyline DataMiner Orchestrator contains a missing authorization vulnerability in its '
                               'deployment handling that allows attackers with access to the DataMiner NATS message '
                               'bus to execute arbitrary code as NT AUTHORITY\\SYSTEM. The Orchestrator accepts '
                               'deployment requests from any client on the message bus without authorizing the '
                               'producer and performs no package signature or trusted-publisher validati…'}],
 'openfda-drug-shortages': [{'id': 'ndc-0597-0495-50-b5d6cd',
                             'dataset': 'openfda-drug-shortages',
                             'published_at': '2026-12-28',
                             'updated_at': '2026-12-28',
                             'title': 'Adalimumab-adbm Injection — Boehringer Ingelheim Pharmaceuticals, Inc.',
                             'category': 'Rheumatology',
                             'severity_or_status': 'To Be Discontinued',
                             'source_key': '0597-0495-50',
                             'archive_key': 'archives/openfda-drug-shortages/2026-12.jsonl.gz',
                             'summary_short': 'Adalimumab-adbm Injection (Injection; Cyltezo, Injection, KIT (NDC '
                                              '0597-0495-50)) — availability: . Status: To Be Discontinued. Updated '
                                              '2026-12-28.',
                             'meta': {'ndc': '0597-0495-50',
                                      'company': 'Boehringer Ingelheim Pharmaceuticals, Inc.',
                                      'status': 'To Be Discontinued',
                                      'availability': '',
                                      'update_type': 'New',
                                      'dosage_form': 'Injection',
                                      'category': 'Rheumatology',
                                      'updated': '2026-12-28'}},
                            {'id': 'ndc-0597-0485-20-8cbdf4',
                             'dataset': 'openfda-drug-shortages',
                             'published_at': '2026-12-28',
                             'updated_at': '2026-12-28',
                             'title': 'Adalimumab-adbm Injection — Boehringer Ingelheim Pharmaceuticals, Inc.',
                             'category': 'Rheumatology',
                             'severity_or_status': 'To Be Discontinued',
                             'source_key': '0597-0485-20',
                             'archive_key': 'archives/openfda-drug-shortages/2026-12.jsonl.gz',
                             'summary_short': 'Adalimumab-adbm Injection (Injection; Cyltezo, Injection, KIT (NDC '
                                              '0597-0485-20)) — availability: . Status: To Be Discontinued. Updated '
                                              '2026-12-28.'}],
 'openfda-recalls': [{'id': 'cfres-224248',
                      'dataset': 'openfda-recalls',
                      'published_at': '2026-12-22',
                      'updated_at': None,
                      'title': 'Edwards Lifesciences, LLC — Generic Name: ECLIPTIS Left Atrial Appendage Exclusion '
                               'System Model/Catalog Number: ECS135, ECS140, ECS145 and ECS150 Product Description: '
                               'Implantable left atrial appendag…',
                      'category': 'Devices',
                      'severity_or_status': 'Open, Classified',
                      'source_key': 'Z-0711-2027',
                      'archive_key': 'archives/openfda-recalls/2026-12.jsonl.gz',
                      'summary_short': 'Due to unintended clip movement or detachment',
                      'meta': {'sub': 'device-recall',
                               'firm': 'Edwards Lifesciences, LLC',
                               'res_number': 'Z-0711-2027',
                               'status': 'Open, Classified',
                               'product_code': 'PZX',
                               'state': 'CA',
                               'initiated': '2026-11-24',
                               'posted': '2026-12-22',
                               'root_cause': 'Under Investigation by firm'}},
                     {'id': 'cfres-224239',
                      'dataset': 'openfda-recalls',
                      'published_at': '2026-12-22',
                      'updated_at': None,
                      'title': 'EBR SYSTEMS INC — WiSE CRT System Electrode REF: M1000. for cardiac resynchronization '
                               'therapy',
                      'category': 'Devices',
                      'severity_or_status': 'Open, Classified',
                      'source_key': 'Z-0759-2027',
                      'archive_key': 'archives/openfda-recalls/2026-12.jsonl.gz',
                      'summary_short': 'Implanted electrode device is unable to distinguish between ultrasound pulses '
                                       'generated by its own transmitter and external pulses from diagnostic '
                                       'ultrasound imaging devices. During diagnostic ultrasound imaging, the '
                                       'electrode may convert external ultrasound pulses into inappropriate pacing, '
                                       'which may result in serious adverse health consequences.'}],
 'sec-8k': [{'id': '0001999371-26-028663',
             'dataset': 'sec-8k',
             'published_at': '2026-12-29',
             'updated_at': None,
             'title': 'Teucrium Commodity Trust — 8-K item 1.01,3.01,5.02,7.01,9.01',
             'category': '1.01,3.01,5.02',
             'severity_or_status': '8-K',
             'source_key': '0001999371-26-028663',
             'archive_key': 'archives/sec-8k/2026-12.jsonl.gz',
             'summary_short': 'Teucrium Commodity Trust filed Form 8-K on 2026-12-29 reporting item(s) '
                              '1.01,3.01,5.02,7.01,9.01. Period 2026-12-22.',
             'meta': {'cik': '1471824',
                      'form': '8-K',
                      'items': ['1.01', '3.01', '5.02', '7.01', '9.01'],
                      'period': '2026-12-22',
                      'sic': '6221',
                      'biz': 'Burlington, VT'}},
            {'id': '0001939433-26-000206',
             'dataset': 'sec-8k',
             'published_at': '2026-12-29',
             'updated_at': None,
             'title': 'Cohen & Steers Income Opportunities REIT, Inc. — 8-K item 7.01',
             'category': '7.01',
             'severity_or_status': '8-K',
             'source_key': '0001939433-26-000206',
             'archive_key': 'archives/sec-8k/2026-12.jsonl.gz',
             'summary_short': 'Cohen & Steers Income Opportunities REIT, Inc. filed Form 8-K on 2026-12-29 reporting '
                              'item(s) 7.01. Period 2026-12-29.'}],
 'sec-form-d': [{'id': '0002172501-26-000001',
                 'dataset': 'sec-form-d',
                 'published_at': '2026-12-29',
                 'updated_at': None,
                 'title': 'BL Qnovia26 Holdings LLC — Form D',
                 'category': 'Lewes, DE',
                 'severity_or_status': 'D',
                 'source_key': '0002172501-26-000001',
                 'archive_key': 'archives/sec-form-d/2026-12.jsonl.gz',
                 'summary_short': 'Form D exempt-offering notice filed by BL Qnovia26 Holdings LLC (CIK 2172501) on '
                                  '2026-12-29',
                 'meta': {'cik': '2172501',
                          'form': 'D',
                          'period': None,
                          'sic': None,
                          'file_num': '021-610061',
                          'biz': 'Lewes, DE'}},
                {'id': '0002172496-26-000001',
                 'dataset': 'sec-form-d',
                 'published_at': '2026-12-29',
                 'updated_at': None,
                 'title': 'BL MB B Holdings LLC — Form D',
                 'category': 'Wilmington, DE',
                 'severity_or_status': 'D',
                 'source_key': '0002172496-26-000001',
                 'archive_key': 'archives/sec-form-d/2026-12.jsonl.gz',
                 'summary_short': 'Form D exempt-offering notice filed by BL MB B Holdings LLC (CIK 2172496) on '
                                  '2026-12-29'}]}
