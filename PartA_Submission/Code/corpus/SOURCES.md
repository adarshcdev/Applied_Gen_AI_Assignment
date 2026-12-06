# Corpus sources

Domain: cloud architecture, security & compliance. All documents are public, freely downloadable and redistributable;
no paywalled, confidential or personal data. Files are deduplicated by SHA-256 and only one version of each document is kept.

## Licence / public-domain statement

- NIST, CISA, NSA, DoD CIO, OMB and GAO publications are works of the US Government and are in the public domain in the US (17 U.S.C. 105).
- AWS whitepapers and Well-Architected guides are publicly published AWS documentation (AWS documentation is released under CC BY-SA 4.0); used here for non-commercial educational purposes with attribution.
- CNCF TAG Security papers come from the Apache-2.0 licensed cncf/tag-security repository.
- PPTX decks are OWASP chapter talk slides published in the OWASP Foundation's public GitHub chapter repositories (OWASP site content: CC BY-SA 4.0). Native .pptx is rare on NIST CSRC (one deck in ~180 crawled presentation pages, and it was over 25 MB), so no NIST decks are included. No PDF was converted to PPTX.

Re-fetch (e.g. in Colab, stdlib only): `python corpus/fetch_corpus.py --inventory corpus/inventory.csv --out corpus/raw` - every `url` in inventory.csv was verified to return the file itself on a plain HTTP GET with a matching sha256. NSA/DoD documents on media.defense.gov were dropped because that host returns 403 to plain HTTP clients.

Rebuild: `python -I corpus/tools/build.py download && python -I corpus/tools/build.py inventory` (candidates in corpus/tools/candidates_pdf.py and corpus/tools/pptx_candidates.tsv).

Per-publisher licence strings:

- **AWS**: Publicly available AWS documentation (AWS Documentation licence: CC BY-SA 4.0); educational use
- **CISA**: Public domain (US Government work, 17 U.S.C. 105)
- **CNCF**: Apache-2.0 (cncf/tag-security repository)
- **GAO**: Public domain (US Government work, 17 U.S.C. 105)
- **NIST**: Public domain (US Government work, 17 U.S.C. 105)
- **OMB**: Public domain (US Government work, 17 U.S.C. 105)
- **OWASP Bangkok Chapter**: CC BY-SA 4.0 (OWASP Foundation website/chapter content)
- **OWASP Bristol-Uk Chapter**: CC BY-SA 4.0 (OWASP Foundation website/chapter content)
- **OWASP Cambridge Chapter**: CC BY-SA 4.0 (OWASP Foundation website/chapter content)
- **OWASP Coimbatore Chapter**: CC BY-SA 4.0 (OWASP Foundation website/chapter content)
- **OWASP Cuiaba Chapter**: CC BY-SA 4.0 (OWASP Foundation website/chapter content)
- **OWASP Italy Chapter**: CC BY-SA 4.0 (OWASP Foundation website/chapter content)
- **OWASP London Chapter**: CC BY-SA 4.0 (OWASP Foundation website/chapter content)
- **OWASP Newcastle-Uk Chapter**: CC BY-SA 4.0 (OWASP Foundation website/chapter content)
- **OWASP Toronto Chapter**: CC BY-SA 4.0 (OWASP Foundation website/chapter content)

## Summary counts

- Documents: **150** (121 PDF, 29 PPTX)
- By doc_type: guide 58, presentation 29, report 10, standard 14, whitepaper 39
- By publisher: AWS 37, CISA 4, CNCF 5, GAO 1, NIST 73, OMB 1, OWASP Bangkok Chapter 1, OWASP Bristol-Uk Chapter 3, OWASP Cambridge Chapter 2, OWASP Coimbatore Chapter 3, OWASP Cuiaba Chapter 1, OWASP Italy Chapter 3, OWASP London Chapter 5, OWASP Newcastle-Uk Chapter 9, OWASP Toronto Chapter 2
- Total pages (PDF): 11855; total slides (PPTX): 910
- Estimated tables: 3070 (PDF: PyMuPDF find_tables on <=25 sampled pages/doc, extrapolated; PPTX: table shapes) - docs with tables: 107
- Estimated images: 4034 (PDF: unique embedded image xrefs per doc, includes logos/icons; PPTX: picture shapes) - docs with images: 148

## Source list

| doc_id | publisher | year | type | pages | title | url |
|---|---|---|---|---|---|---|
| aws_availability-and-beyond-improving-resilience | AWS | 2022 | whitepaper | 42 | Availability and Beyond: Understanding and Improving the Resilience of Distributed Systems on AWS | https://docs.aws.amazon.com/pdfs/whitepapers/latest/availability-and-beyond-improving-resilience/availability-and-beyond-improving-resilience.pdf |
| aws_aws-best-practices-ddos-resiliency | AWS | 2023 | whitepaper | 68 | AWS Best Practices for DDoS Resiliency | https://docs.aws.amazon.com/pdfs/whitepapers/latest/aws-best-practices-ddos-resiliency/aws-best-practices-ddos-resiliency.pdf |
| aws_aws-caf-security-perspective | AWS | 2023 | whitepaper | 76 | AWS CAF Security Perspective | https://docs.aws.amazon.com/pdfs/whitepapers/latest/aws-caf-security-perspective/aws-caf-security-perspective.pdf |
| aws_aws-fault-isolation-boundaries | AWS | 2022 | whitepaper | 55 | AWS Fault Isolation Boundaries | https://docs.aws.amazon.com/pdfs/whitepapers/latest/aws-fault-isolation-boundaries/aws-fault-isolation-boundaries.pdf |
| aws_aws-overview | AWS | 2023 | whitepaper | 162 | Overview of Amazon Web Services | https://docs.aws.amazon.com/pdfs/whitepapers/latest/aws-overview/aws-overview.pdf |
| aws_aws-risk-and-compliance | AWS | 2023 | whitepaper | 20 | AWS Risk and Compliance | https://docs.aws.amazon.com/pdfs/whitepapers/latest/aws-risk-and-compliance/aws-risk-and-compliance.pdf |
| aws_aws-security-incident-response-guide | AWS | 2024 | whitepaper | 77 | AWS Security Incident Response Guide | https://docs.aws.amazon.com/pdfs/whitepapers/latest/aws-security-incident-response-guide/aws-security-incident-response-guide.pdf |
| aws_building-scalable-secure-multi-vpc-network-infrastructure | AWS | 2023 | whitepaper | 76 | Building a Scalable and Secure Multi-VPC AWS Network Infrastructure | https://docs.aws.amazon.com/pdfs/whitepapers/latest/building-scalable-secure-multi-vpc-network-infrastructure/building-scalable-secure-multi-vpc-network-infrastructure.pdf |
| aws_data-classification | AWS | 2020 | whitepaper | 29 | Data Classification: Secure Cloud Adoption | https://docs.aws.amazon.com/pdfs/whitepapers/latest/data-classification/data-classification.pdf |
| aws_disaster-recovery-workloads-on-aws | AWS | 2022 | whitepaper | 40 | Disaster Recovery of Workloads on AWS: Recovery in the Cloud | https://docs.aws.amazon.com/pdfs/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-workloads-on-aws.pdf |
| aws_establishing-your-cloud-foundation-on-aws | AWS | 2023 | whitepaper | 86 | Establishing Your Cloud Foundation on AWS | https://docs.aws.amazon.com/pdfs/whitepapers/latest/establishing-your-cloud-foundation-on-aws/establishing-your-cloud-foundation-on-aws.pdf |
| aws_hybrid-connectivity | AWS | 2023 | whitepaper | 62 | Hybrid Connectivity | https://docs.aws.amazon.com/pdfs/whitepapers/latest/hybrid-connectivity/hybrid-connectivity.pdf |
| aws_introduction-aws-security | AWS | 2023 | whitepaper | 17 | Introduction to AWS Security | https://docs.aws.amazon.com/pdfs/whitepapers/latest/introduction-aws-security/introduction-aws-security.pdf |
| aws_logical-separation | AWS | 2023 | whitepaper | 29 | Logical Separation on AWS | https://docs.aws.amazon.com/pdfs/whitepapers/latest/logical-separation/logical-separation.pdf |
| aws_microservices-on-aws | AWS | 2023 | whitepaper | 45 | Implementing Microservices on AWS | https://docs.aws.amazon.com/pdfs/whitepapers/latest/microservices-on-aws/microservices-on-aws.pdf |
| aws_navigating-gdpr-compliance | AWS | 2022 | whitepaper | 75 | Navigating GDPR Compliance on AWS | https://docs.aws.amazon.com/pdfs/whitepapers/latest/navigating-gdpr-compliance/navigating-gdpr-compliance.pdf |
| aws_organizing-your-aws-environment | AWS | 2024 | whitepaper | 99 | Organizing Your AWS Environment Using Multiple Accounts | https://docs.aws.amazon.com/pdfs/whitepapers/latest/organizing-your-aws-environment/organizing-your-aws-environment.pdf |
| aws_overview-aws-cloud-adoption-framework | AWS | 2023 | whitepaper | 42 | An Overview of the AWS Cloud Adoption Framework | https://docs.aws.amazon.com/pdfs/whitepapers/latest/overview-aws-cloud-adoption-framework/overview-aws-cloud-adoption-framework.pdf |
| aws_overview-deployment-options | AWS | 2023 | whitepaper | 43 | Overview of Deployment Options on AWS | https://docs.aws.amazon.com/pdfs/whitepapers/latest/overview-deployment-options/overview-deployment-options.pdf |
| aws_practicing-continuous-integration-continuous-delivery | AWS | 2023 | whitepaper | 55 | Practicing Continuous Integration and Continuous Delivery on AWS | https://docs.aws.amazon.com/pdfs/whitepapers/latest/practicing-continuous-integration-continuous-delivery/practicing-continuous-integration-continuous-delivery.pdf |
| aws_saas-tenant-isolation-strategies | AWS | 2020 | whitepaper | 47 | SaaS Tenant Isolation Strategies | https://docs.aws.amazon.com/pdfs/whitepapers/latest/saas-tenant-isolation-strategies/saas-tenant-isolation-strategies.pdf |
| aws_secure-content-delivery-amazon-cloudfront | AWS | 2023 | whitepaper | 27 | Secure Content Delivery with Amazon CloudFront | https://docs.aws.amazon.com/pdfs/whitepapers/latest/secure-content-delivery-amazon-cloudfront/secure-content-delivery-amazon-cloudfront.pdf |
| aws_security-reference-architecture | AWS | 2024 | guide | 205 | AWS Security Reference Architecture (AWS SRA) | https://docs.aws.amazon.com/pdfs/prescriptive-guidance/latest/security-reference-architecture/security-reference-architecture.pdf |
| aws_serverless-multi-tier-architectures-api-gateway-lambda | AWS | 2021 | whitepaper | 32 | AWS Serverless Multi-Tier Architectures | https://docs.aws.amazon.com/pdfs/whitepapers/latest/serverless-multi-tier-architectures-api-gateway-lambda/serverless-multi-tier-architectures-api-gateway-lambda.pdf |
| aws_tagging-best-practices | AWS | 2023 | whitepaper | 52 | Best Practices for Tagging AWS Resources | https://docs.aws.amazon.com/pdfs/whitepapers/latest/tagging-best-practices/tagging-best-practices.pdf |
| aws_wellarchitected-cost-optimization-pillar | AWS | 2024 | whitepaper | 155 | AWS Well-Architected: Cost Optimization Pillar | https://docs.aws.amazon.com/pdfs/wellarchitected/latest/cost-optimization-pillar/wellarchitected-cost-optimization-pillar.pdf |
| aws_wellarchitected-financial-services-industry-lens | AWS | 2024 | whitepaper | 193 | AWS Well-Architected: Financial Services Industry Lens | https://docs.aws.amazon.com/pdfs/wellarchitected/latest/financial-services-industry-lens/wellarchitected-financial-services-industry-lens.pdf |
| aws_wellarchitected-framework | AWS | 2024 | whitepaper | 1135 | AWS Well-Architected: AWS Well-Architected Framework | https://docs.aws.amazon.com/pdfs/wellarchitected/latest/framework/wellarchitected-framework.pdf |
| aws_wellarchitected-iot-lens | AWS | 2024 | whitepaper | 244 | AWS Well-Architected: IoT Lens | https://docs.aws.amazon.com/pdfs/wellarchitected/latest/iot-lens/wellarchitected-iot-lens.pdf |
| aws_wellarchitected-machine-learning-lens | AWS | 2024 | whitepaper | 370 | AWS Well-Architected: Machine Learning Lens | https://docs.aws.amazon.com/pdfs/wellarchitected/latest/machine-learning-lens/wellarchitected-machine-learning-lens.pdf |
| aws_wellarchitected-operational-excellence-pillar | AWS | 2024 | whitepaper | 226 | AWS Well-Architected: Operational Excellence Pillar | https://docs.aws.amazon.com/pdfs/wellarchitected/latest/operational-excellence-pillar/wellarchitected-operational-excellence-pillar.pdf |
| aws_wellarchitected-performance-efficiency-pillar | AWS | 2024 | whitepaper | 124 | AWS Well-Architected: Performance Efficiency Pillar | https://docs.aws.amazon.com/pdfs/wellarchitected/latest/performance-efficiency-pillar/wellarchitected-performance-efficiency-pillar.pdf |
| aws_wellarchitected-reliability-pillar | AWS | 2024 | whitepaper | 274 | AWS Well-Architected: Reliability Pillar | https://docs.aws.amazon.com/pdfs/wellarchitected/latest/reliability-pillar/wellarchitected-reliability-pillar.pdf |
| aws_wellarchitected-saas-lens | AWS | 2024 | whitepaper | 88 | AWS Well-Architected: SaaS Lens | https://docs.aws.amazon.com/pdfs/wellarchitected/latest/saas-lens/wellarchitected-saas-lens.pdf |
| aws_wellarchitected-security-pillar | AWS | 2024 | whitepaper | 240 | AWS Well-Architected: Security Pillar | https://docs.aws.amazon.com/pdfs/wellarchitected/latest/security-pillar/wellarchitected-security-pillar.pdf |
| aws_wellarchitected-serverless-applications-lens | AWS | 2024 | whitepaper | 104 | AWS Well-Architected: Serverless Applications Lens | https://docs.aws.amazon.com/pdfs/wellarchitected/latest/serverless-applications-lens/wellarchitected-serverless-applications-lens.pdf |
| aws_wellarchitected-sustainability-pillar | AWS | 2024 | whitepaper | 97 | AWS Well-Architected: Sustainability Pillar | https://docs.aws.amazon.com/pdfs/wellarchitected/latest/sustainability-pillar/wellarchitected-sustainability-pillar.pdf |
| cisa_Federal_Government_Cybersecurity_Incident_and_Vulnerability_Response_Playbooks_508C | CISA | 2021 | guide | 44 | Federal Government Cybersecurity Incident and Vulnerability Response Playbooks | https://www.cisa.gov/sites/default/files/2024-08/Federal_Government_Cybersecurity_Incident_and_Vulnerability_Response_Playbooks_508C.pdf |
| cisa_SecureByDesign_1025_508c | CISA | 2023 | guide | 36 | Secure by Design: Shifting the Balance of Cybersecurity Risk | https://www.cisa.gov/sites/default/files/2023-10/SecureByDesign_1025_508c.pdf |
| cisa_cloud_security_technical_reference_architecture_2 | CISA | 2023 | guide | 70 | Cloud Security Technical Reference Architecture v2 | https://www.cisa.gov/sites/default/files/2023-02/cloud_security_technical_reference_architecture_2.pdf |
| cisa_zero_trust_maturity_model_v2_508 | CISA | 2023 | standard | 32 | Zero Trust Maturity Model Version 2.0 | https://www.cisa.gov/sites/default/files/2023-04/zero_trust_maturity_model_v2_508.pdf |
| cncf_CNCF_cloud-native-security-whitepaper-May2022-v2 | CNCF | 2022 | whitepaper | 55 | Cloud Native Security Whitepaper v2 | https://raw.githubusercontent.com/cncf/tag-security/main/community/resources/security-whitepaper/v2/CNCF_cloud-native-security-whitepaper-May2022-v2.pdf |
| cncf_Open_and_Secure | CNCF | 2021 | guide | 65 | Open and Secure: A Manual for Practicing Threat Modeling | https://raw.githubusercontent.com/cncf/tag-security/main/community/assessments/Open_and_Secure.pdf |
| cncf_Secure_Software_Factory_Whitepaper | CNCF | 2022 | whitepaper | 22 | Secure Software Factory Reference Architecture | https://raw.githubusercontent.com/cncf/tag-security/main/community/working-groups/supply-chain-security/secure-software-factory/Secure_Software_Factory_Whitepaper.pdf |
| cncf_Software_Supply_Chain_Practices_whitepaper_v2 | CNCF | 2024 | whitepaper | 37 | Software Supply Chain Best Practices v2 | https://raw.githubusercontent.com/cncf/tag-security/main/community/working-groups/supply-chain-security/supply-chain-security-paper-v2/Software_Supply_Chain_Practices_whitepaper_v2.pdf |
| cncf_handbook-fuzzing | CNCF | 2023 | guide | 68 | Security Fuzzing Handbook | https://raw.githubusercontent.com/cncf/tag-security/main/community/resources/security-fuzzing-handbook/handbook-fuzzing.pdf |
| gao_gao-19-58 | GAO | 2019 | report | 142 | Cloud Computing: Agencies Have Increased Usage and Realized Benefits | https://www.gao.gov/assets/gao-19-58.pdf |
| nist_NIST.AI.100-1 | NIST | 2023 | standard | 48 | Artificial Intelligence Risk Management Framework (AI RMF 1.0) | https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf |
| nist_NIST.CSWP.01162020 | NIST | 2020 | standard | 43 | NIST Privacy Framework Version 1.0 | https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.01162020.pdf |
| nist_NIST.CSWP.29 | NIST | 2024 | standard | 32 | The NIST Cybersecurity Framework (CSF) 2.0 | https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf |
| nist_NIST.IR.8176 | NIST | 2017 | report | 37 | Security Assurance Requirements for Linux Application Container Deployments | https://nvlpubs.nist.gov/nistpubs/ir/2017/NIST.IR.8176.pdf |
| nist_NIST.IR.8202 | NIST | 2018 | report | 68 | Blockchain Technology Overview | https://nvlpubs.nist.gov/nistpubs/ir/2018/NIST.IR.8202.pdf |
| nist_NIST.IR.8228 | NIST | 2019 | report | 44 | Considerations for Managing IoT Cybersecurity and Privacy Risks | https://nvlpubs.nist.gov/nistpubs/ir/2019/NIST.IR.8228.pdf |
| nist_NIST.IR.8286 | NIST | 2020 | report | 75 | Integrating Cybersecurity and Enterprise Risk Management (ERM) | https://nvlpubs.nist.gov/nistpubs/ir/2020/NIST.IR.8286.pdf |
| nist_NIST.IR.8320 | NIST | 2022 | report | 94 | Hardware-Enabled Security: Enabling a Layered Approach to Platform Security for Cloud and Edge Computing Use Cases | https://nvlpubs.nist.gov/nistpubs/ir/2022/NIST.IR.8320.pdf |
| nist_NIST.IR.8320A | NIST | 2021 | report | 48 | Hardware-Enabled Security: Container Platform Security Prototype | https://nvlpubs.nist.gov/nistpubs/ir/2021/NIST.IR.8320A.pdf |
| nist_NIST.IR.8374 | NIST | 2022 | report | 29 | Ransomware Risk Management: A Cybersecurity Framework Profile | https://nvlpubs.nist.gov/nistpubs/ir/2022/NIST.IR.8374.pdf |
| nist_NIST.IR.8401 | NIST | 2022 | report | 67 | Satellite Ground Segment: Applying the Cybersecurity Framework | https://nvlpubs.nist.gov/nistpubs/ir/2022/NIST.IR.8401.pdf |
| nist_NIST.IR.8432 | NIST | 2023 | report | 55 | Cybersecurity of Genomic Data | https://nvlpubs.nist.gov/nistpubs/ir/2023/NIST.IR.8432.pdf |
| nist_NIST.SP.500-291r2 | NIST | 2013 | guide | 113 | NIST Cloud Computing Standards Roadmap | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.500-291r2.pdf |
| nist_NIST.SP.500-293 | NIST | 2014 | guide | 140 | US Government Cloud Computing Technology Roadmap Volume I | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.500-293.pdf |
| nist_NIST.SP.500-307 | NIST | 2018 | guide | 42 | Cloud Computing Service Metrics Description | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.500-307.pdf |
| nist_NIST.SP.500-316 | NIST | 2015 | guide | 18 | Framework for Cloud Usability | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.500-316.pdf |
| nist_NIST.SP.500-322 | NIST | 2018 | guide | 27 | Evaluation of Cloud Computing Services Based on NIST SP 800-145 | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.500-322.pdf |
| nist_NIST.SP.500-332 | NIST | 2020 | guide | 92 | The NIST Cloud Federation Reference Architecture | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.500-332.pdf |
| nist_NIST.SP.800-124r2 | NIST | 2023 | guide | 61 | Guidelines for Managing the Security of Mobile Devices in the Enterprise | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-124r2.pdf |
| nist_NIST.SP.800-125Ar1 | NIST | 2018 | guide | 39 | Security Recommendations for Server-based Hypervisor Platforms | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-125Ar1.pdf |
| nist_NIST.SP.800-125B | NIST | 2016 | guide | 30 | Secure Virtual Network Configuration for Virtual Machine (VM) Protection | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-125B.pdf |
| nist_NIST.SP.800-128 | NIST | 2011 | guide | 99 | Guide for Security-Focused Configuration Management of Information Systems | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-128.pdf |
| nist_NIST.SP.800-137A | NIST | 2020 | guide | 77 | Assessing Information Security Continuous Monitoring (ISCM) Programs | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-137A.pdf |
| nist_NIST.SP.800-150 | NIST | 2016 | guide | 43 | Guide to Cyber Threat Information Sharing | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-150.pdf |
| nist_NIST.SP.800-160v1r1 | NIST | 2022 | guide | 195 | Engineering Trustworthy Secure Systems | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-160v1r1.pdf |
| nist_NIST.SP.800-160v2r1 | NIST | 2021 | guide | 310 | Developing Cyber-Resilient Systems: A Systems Security Engineering Approach | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-160v2r1.pdf |
| nist_NIST.SP.800-161r1 | NIST | 2022 | guide | 327 | Cybersecurity Supply Chain Risk Management Practices for Systems and Organizations | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-161r1.pdf |
| nist_NIST.SP.800-162 | NIST | 2014 | guide | 47 | Guide to Attribute Based Access Control (ABAC) Definition and Considerations | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-162.pdf |
| nist_NIST.SP.800-167 | NIST | 2015 | guide | 24 | Guide to Application Whitelisting | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-167.pdf |
| nist_NIST.SP.800-171Ar3 | NIST | 2024 | standard | 123 | Assessing Security Requirements for Controlled Unclassified Information | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-171Ar3.pdf |
| nist_NIST.SP.800-171r3 | NIST | 2024 | standard | 120 | Protecting Controlled Unclassified Information in Nonfederal Systems and Organizations | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-171r3.pdf |
| nist_NIST.SP.800-172 | NIST | 2021 | standard | 85 | Enhanced Security Requirements for Protecting Controlled Unclassified Information | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-172.pdf |
| nist_NIST.SP.800-178 | NIST | 2016 | guide | 68 | A Comparison of Attribute Based Access Control (ABAC) Standards for Data Service Applications | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-178.pdf |
| nist_NIST.SP.800-184 | NIST | 2016 | guide | 53 | Guide for Cybersecurity Event Recovery | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-184.pdf |
| nist_NIST.SP.800-189 | NIST | 2019 | guide | 81 | Resilient Interdomain Traffic Exchange: BGP Security and DDoS Mitigation | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-189.pdf |
| nist_NIST.SP.800-190 | NIST | 2017 | guide | 63 | Application Container Security Guide | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-190.pdf |
| nist_NIST.SP.800-192 | NIST | 2017 | guide | 68 | Verification and Test Methods for Access Control Policies/Models | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-192.pdf |
| nist_NIST.SP.800-193 | NIST | 2018 | guide | 45 | Platform Firmware Resiliency Guidelines | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-193.pdf |
| nist_NIST.SP.800-201 | NIST | 2024 | guide | 39 | NIST Cloud Computing Forensic Reference Architecture | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-201.pdf |
| nist_NIST.SP.800-204 | NIST | 2019 | guide | 50 | Security Strategies for Microservices-based Application Systems | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-204.pdf |
| nist_NIST.SP.800-204A | NIST | 2020 | guide | 27 | Building Secure Microservices-based Applications Using Service-Mesh Architecture | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-204A.pdf |
| nist_NIST.SP.800-204B | NIST | 2021 | guide | 41 | Attribute-based Access Control for Microservices-based Applications Using a Service Mesh | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-204B.pdf |
| nist_NIST.SP.800-204C | NIST | 2022 | guide | 45 | Implementation of DevSecOps for a Microservices-based Application with Service Mesh | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-204C.pdf |
| nist_NIST.SP.800-207 | NIST | 2020 | guide | 59 | Zero Trust Architecture | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-207.pdf |
| nist_NIST.SP.800-207A | NIST | 2023 | guide | 31 | A Zero Trust Architecture Model for Access Control in Cloud-Native Applications in Multi-Location Environments | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-207A.pdf |
| nist_NIST.SP.800-209 | NIST | 2020 | guide | 79 | Security Guidelines for Storage Infrastructure | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-209.pdf |
| nist_NIST.SP.800-210 | NIST | 2020 | guide | 34 | General Access Control Guidance for Cloud Systems | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-210.pdf |
| nist_NIST.SP.800-213 | NIST | 2021 | guide | 47 | IoT Device Cybersecurity Guidance for the Federal Government | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-213.pdf |
| nist_NIST.SP.800-215 | NIST | 2022 | guide | 41 | Guide to a Secure Enterprise Network Landscape | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-215.pdf |
| nist_NIST.SP.800-216 | NIST | 2023 | guide | 37 | Recommendations for Federal Vulnerability Disclosure Guidelines | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-216.pdf |
| nist_NIST.SP.800-218 | NIST | 2022 | standard | 36 | Secure Software Development Framework (SSDF) Version 1.1 | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-218.pdf |
| nist_NIST.SP.800-221A | NIST | 2023 | guide | 20 | Information and Communications Technology (ICT) Risk Outcomes | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-221A.pdf |
| nist_NIST.SP.800-37r2 | NIST | 2018 | standard | 183 | Risk Management Framework for Information Systems and Organizations | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-37r2.pdf |
| nist_NIST.SP.800-40r4 | NIST | 2022 | guide | 28 | Guide to Enterprise Patch Management Planning | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-40r4.pdf |
| nist_NIST.SP.800-46r2 | NIST | 2016 | guide | 53 | Guide to Enterprise Telework, Remote Access, and BYOD Security | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-46r2.pdf |
| nist_NIST.SP.800-52r2 | NIST | 2019 | guide | 72 | Guidelines for the Selection, Configuration, and Use of TLS Implementations | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-52r2.pdf |
| nist_NIST.SP.800-53Ar5 | NIST | 2022 | standard | 733 | Assessing Security and Privacy Controls in Information Systems and Organizations | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53Ar5.pdf |
| nist_NIST.SP.800-53r5 | NIST | 2020 | standard | 492 | Security and Privacy Controls for Information Systems and Organizations | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf |
| nist_NIST.SP.800-57pt1r5 | NIST | 2020 | guide | 171 | Recommendation for Key Management: Part 1 - General | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-57pt1r5.pdf |
| nist_NIST.SP.800-61r3 | NIST | 2025 | guide | 48 | Incident Response Recommendations and Considerations for Cybersecurity Risk Management | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-61r3.pdf |
| nist_NIST.SP.800-63-3 | NIST | 2017 | standard | 76 | Digital Identity Guidelines | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-63-3.pdf |
| nist_NIST.SP.800-63b | NIST | 2017 | standard | 80 | Digital Identity Guidelines: Authentication and Lifecycle Management | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-63b.pdf |
| nist_NIST.SP.800-77r1 | NIST | 2020 | guide | 166 | Guide to IPsec VPNs | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-77r1.pdf |
| nist_NIST.SP.800-81-2 | NIST | 2013 | guide | 131 | Secure Domain Name System (DNS) Deployment Guide | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-81-2.pdf |
| nist_NIST.SP.800-88r1 | NIST | 2014 | guide | 65 | Guidelines for Media Sanitization | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-88r1.pdf |
| nist_nistspecialpublication800-115 | NIST | 2008 | guide | 80 | Technical Guide to Information Security Testing and Assessment | https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-115.pdf |
| nist_nistspecialpublication800-125 | NIST | 2011 | guide | 35 | Guide to Security for Full Virtualization Technologies | https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-125.pdf |
| nist_nistspecialpublication800-137 | NIST | 2011 | guide | 80 | Information Security Continuous Monitoring for Federal Information Systems | https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-137.pdf |
| nist_nistspecialpublication800-144 | NIST | 2011 | guide | 80 | Guidelines on Security and Privacy in Public Cloud Computing | https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-144.pdf |
| nist_nistspecialpublication800-145 | NIST | 2011 | standard | 7 | The NIST Definition of Cloud Computing | https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-145.pdf |
| nist_nistspecialpublication800-146 | NIST | 2012 | guide | 81 | Cloud Computing Synopsis and Recommendations | https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-146.pdf |
| nist_nistspecialpublication800-30r1 | NIST | 2012 | guide | 95 | Guide for Conducting Risk Assessments | https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-30r1.pdf |
| nist_nistspecialpublication800-92 | NIST | 2006 | guide | 72 | Guide to Computer Security Log Management | https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-92.pdf |
| omb_M-22-09 | OMB | 2022 | guide | 29 | M-22-09 Moving the U.S. Government Toward Zero Trust Cybersecurity Principles | https://www.whitehouse.gov/wp-content/uploads/2022/01/M-22-09.pdf |
| owaspbangkokchapter_2023-05-19_OWASP-HoneyTraps | OWASP Bangkok Chapter | 2023 | presentation | 47 | 2023-05-19 OWASP-HoneyTraps | https://raw.githubusercontent.com/OWASP/www-chapter-bangkok/main/slides/2023/2023-05-19_OWASP-HoneyTraps.pptx |
| owaspbristolukchapter_Enhance_Your_Security_Posture_with_the_Power_of_Threat_Modelling | OWASP Bristol-Uk Chapter | 2025 | presentation | 33 | Enhance Your Security Posture with the Power of Threat Modelling | https://raw.githubusercontent.com/OWASP/www-chapter-bristol-uk/main/assets/slides/2025/Enhance_Your_Security_Posture_with_the_Power_of_Threat_Modelling.pptx |
| owaspbristolukchapter_HowToHackAnNpmPackage | OWASP Bristol-Uk Chapter | 2025 | presentation | 49 | HowToHackAnNpmPackage | https://raw.githubusercontent.com/OWASP/www-chapter-bristol-uk/main/assets/slides/2025/HowToHackAnNpmPackage.pptx |
| owaspbristolukchapter_OWASPBristol-2018-02-19-Blockchain-Security | OWASP Bristol-Uk Chapter | 2018 | presentation | 41 | OWASPBristol-2018-02-19-Blockchain-Security | https://raw.githubusercontent.com/OWASP/www-chapter-bristol-uk/main/assets/slides/2018/OWASPBristol-2018-02-19-Blockchain-Security.pptx |
| owaspcambridgechapter_GDPR | OWASP Cambridge Chapter | 2017 | presentation | 19 | GDPR | https://raw.githubusercontent.com/OWASP/www-chapter-cambridge/master/presentations/prev/GDPR.pptx |
| owaspcambridgechapter_OWASP_Cambridge_Myths_and_Truths_Cyber_Threat_Hunting_and_Intelligence_in_IoT_Environments | OWASP Cambridge Chapter | 2006 | presentation | 23 | OWASP Cambridge Myths and Truths Cyber Threat Hunting and Intelligence in IoT Environments | https://raw.githubusercontent.com/OWASP/www-chapter-cambridge/master/presentations/prev/OWASP_Cambridge_Myths_and_Truths_Cyber_Threat_Hunting_and_Intelligence_in_IoT_Environments.pptx |
| owaspcoimbatorechapter_EDR | OWASP Coimbatore Chapter | 2025 | presentation | 11 | EDR | https://raw.githubusercontent.com/OWASP/www-chapter-coimbatore/master/assets/files/1NOV2025/EDR.pptx |
| owaspcoimbatorechapter_Intro_20to_20Red_20Teaming | OWASP Coimbatore Chapter | 2024 | presentation | 40 | Intro to Red Teaming | https://raw.githubusercontent.com/OWASP/www-chapter-coimbatore/master/assets/files/Intro%20to%20Red%20Teaming.pptx |
| owaspcoimbatorechapter_NetworkSecurity | OWASP Coimbatore Chapter | 2025 | presentation | 20 | NetworkSecurity | https://raw.githubusercontent.com/OWASP/www-chapter-coimbatore/master/assets/files/1NOV2025/NetworkSecurity.pptx |
| owaspcuiabachapter_OWASP_20Top_2010_20-_202017_20RC1-English | OWASP Cuiaba Chapter | 2017 | presentation | 23 | OWASP Top 10 - 2017 RC1-English | https://raw.githubusercontent.com/OWASP/www-chapter-cuiaba/master/Projetos/Tradu%C3%A7%C3%B5es/OWASP%20Top%2010%202017/modelo-US/drafts/OWASP%20Top%2010%20-%202017%20RC1-English.pptx |
| owaspitalychapter_n.2_20Simone_20Onofri_20-_20OWASP_20Italy_20Day_202025_20-_20Threat_20Modeling_20Digital_2 | OWASP Italy Chapter | 2025 | presentation | 25 | Simone Onofri - OWASP Italy Day 2025 - Threat Modeling Digital Credentials | https://raw.githubusercontent.com/OWASP/www-chapter-italy/master/assets/images/2025/n.2%20Simone%20Onofri%20-%20OWASP%20Italy%20Day%202025%20-%20Threat%20Modeling%20Digital%20Credentials.pptx |
| owaspitalychapter_n.3_20Marco_20Morana_20-_20OWASP_202025_20Day_20Italy | OWASP Italy Chapter | 2025 | presentation | 12 | Marco Morana - OWASP 2025 Day Italy | https://raw.githubusercontent.com/OWASP/www-chapter-italy/master/assets/images/2025/n.3%20Marco%20Morana%20-%20OWASP%202025%20Day%20Italy.pptx |
| owaspitalychapter_n.9_20Fabrizio_20Bugli_20-_20Threats_20in_20Models_3B_20Considerations_20and_20Impact_20of | OWASP Italy Chapter | 2025 | presentation | 11 | Fabrizio Bugli - Threats in Models; Considerations and Impact of AI Supply Chain in Application Security | https://raw.githubusercontent.com/OWASP/www-chapter-italy/master/assets/images/2025/n.9%20Fabrizio%20Bugli%20-%20Threats%20in%20Models%3B%20Considerations%20and%20Impact%20of%20AI%20Supply%20Chain%20in%20Application%20Security.pptx |
| owasplondonchapter_Developer_Top_Ten_Core_Controls_v4.2 | OWASP London Chapter | 2011 | presentation | 43 | Developer Top Ten Core Controls v4.2 | https://raw.githubusercontent.com/OWASP/www-chapter-london/master/assets/slides/Developer_Top_Ten_Core_Controls_v4.2.pptx |
| owasplondonchapter_OWASP-London-CISO-Guidevs1 | OWASP London Chapter | 2005 | presentation | 15 | OWASP-London-CISO-Guidevs1 | https://raw.githubusercontent.com/OWASP/www-chapter-london/master/assets/slides/OWASP-London-CISO-Guidevs1.pptx |
| owasplondonchapter_OWASPLondon20161124_PCI_View_From_The_Bridge | OWASP London Chapter | 2016 | presentation | 34 | PCI View From The Bridge | https://raw.githubusercontent.com/OWASP/www-chapter-london/master/assets/slides/OWASPLondon20161124_PCI_View_From_The_Bridge.pptx |
| owasplondonchapter_OWASPLondon20161124_SecurityCouncil | OWASP London Chapter | 2016 | presentation | 11 | SecurityCouncil | https://raw.githubusercontent.com/OWASP/www-chapter-london/master/assets/slides/OWASPLondon20161124_SecurityCouncil.pptx |
| owasplondonchapter_OWASP_London_2017-01-26_David_Johansson_Identities_Exposed | OWASP London Chapter | 2017 | presentation | 34 | David Johansson Identities Exposed | https://raw.githubusercontent.com/OWASP/www-chapter-london/master/assets/slides/OWASP_London_2017-01-26_David_Johansson_Identities_Exposed.pptx |
| owaspnewcastleukchapter_2015-03-24-OWASP_Compliance_for_Devs | OWASP Newcastle-Uk Chapter | 2015 | presentation | 42 | OWASP Compliance for Devs | https://raw.githubusercontent.com/OWASP/www-chapter-newcastle-uk/master/presentations/2015-03-24-OWASP_Compliance_for_Devs.pptx |
| owaspnewcastleukchapter_2015-05-29-An_introduction_to_penetration_testing | OWASP Newcastle-Uk Chapter | 2015 | presentation | 26 | An introduction to penetration testing | https://raw.githubusercontent.com/OWASP/www-chapter-newcastle-uk/master/presentations/2015-05-29-An_introduction_to_penetration_testing.pptx |
| owaspnewcastleukchapter_2015-05-29-Threat_Modeling_Presentation | OWASP Newcastle-Uk Chapter | 2015 | presentation | 36 | Threat Modeling Presentation | https://raw.githubusercontent.com/OWASP/www-chapter-newcastle-uk/master/presentations/2015-05-29-Threat_Modeling_Presentation.pptx |
| owaspnewcastleukchapter_2015-09-29-OWASP_Mobile_Security_Project_Newcastle_Chapter_Sept_2015 | OWASP Newcastle-Uk Chapter | 2015 | presentation | 25 | OWASP Mobile Security Project Newcastle Chapter Sept 2015 | https://raw.githubusercontent.com/OWASP/www-chapter-newcastle-uk/master/presentations/2015-09-29-OWASP_Mobile_Security_Project_Newcastle_Chapter_Sept_2015.pptx |
| owaspnewcastleukchapter_2015-11-24-OWASPNewcastle_the_problem_with_proving_identity | OWASP Newcastle-Uk Chapter | 2015 | presentation | 32 | OWASPNewcastle the problem with proving identity | https://raw.githubusercontent.com/OWASP/www-chapter-newcastle-uk/master/presentations/2015-11-24-OWASPNewcastle_the_problem_with_proving_identity.pptx |
| owaspnewcastleukchapter_2015-11-24-Owaspnewcastle-real_world_defence_in_depth | OWASP Newcastle-Uk Chapter | 2015 | presentation | 30 | Owaspnewcastle-real world defence in depth | https://raw.githubusercontent.com/OWASP/www-chapter-newcastle-uk/master/presentations/2015-11-24-Owaspnewcastle-real_world_defence_in_depth.pptx |
| owaspnewcastleukchapter_2017-11-21-Modern_DevOps_and_security | OWASP Newcastle-Uk Chapter | 2017 | presentation | 7 | Modern DevOps and security | https://raw.githubusercontent.com/OWASP/www-chapter-newcastle-uk/master/presentations/2017-11-21-Modern_DevOps_and_security.pptx |
| owaspnewcastleukchapter_2018-03-27-AutomatedThreats-Newcastle-20180327 | OWASP Newcastle-Uk Chapter | 2018 | presentation | 66 | AutomatedThreats-Newcastle-20180327 | https://raw.githubusercontent.com/OWASP/www-chapter-newcastle-uk/master/presentations/2018-03-27-AutomatedThreats-Newcastle-20180327.pptx |
| owaspnewcastleukchapter_2019-09-23-IntelligenceLedRiskManagement | OWASP Newcastle-Uk Chapter | 2019 | presentation | 18 | IntelligenceLedRiskManagement | https://raw.githubusercontent.com/OWASP/www-chapter-newcastle-uk/master/presentations/2019-09-23-IntelligenceLedRiskManagement.pptx |
| owasptorontochapter_Privacy_20in_20Development_20_28Distribution_29 | OWASP Toronto Chapter | 2025 | presentation | 17 | Privacy in Development (Distribution) | https://raw.githubusercontent.com/OWASP/www-chapter-toronto/master/assets/slides/2025/01/Privacy%20in%20Development%20%28Distribution%29.pptx |
| owasptorontochapter_the_current_state_of_insecure_deserialization | OWASP Toronto Chapter | 2023 | presentation | 120 | the current state of insecure deserialization | https://raw.githubusercontent.com/OWASP/www-chapter-toronto/master/assets/slides/2023/01/the_current_state_of_insecure_deserialization.pptx |
