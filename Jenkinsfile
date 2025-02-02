/*
Requrements:
PR Destination branch should be named as development
credential:  
    BitbucketUser
    SonarQube
Parameter:
    baseBranch: the base branch name
Need to create an additional parameter called 'webhookToken' which will contain stash-sonar-webhook-token    
*/

import groovy.json.JsonSlurper

def K8sDeploymentFiles                   = "k8s-deployment.yaml"
def environmentFileName                  = "parameters.groovy"
def ApplicationDirName                   = 'DemoApplication'
pipeline {
    agent {
        kubernetes {
          defaultContainer 'jnlp'
          yaml """
kind: Pod
metadata:
  name: kaniko
  namesapce: default
spec:
  containers:
  - name: jq
    image: 727646484463.dkr.ecr.us-east-1.amazonaws.com/docker-hub/kousik86/baseline-repository:jq-latest
    imagePullPolicy: IfNotPresent
    command:
    - cat
    tty: true
    volumeMounts:
    - name: sonarqube-token-gen
      mountPath: /tmp 
  - name: python
    image: 727646484463.dkr.ecr.us-east-1.amazonaws.com/docker-hub/library/python:3.13.1
    imagePullPolicy: IfNotPresent
    command:
    - cat
    tty: true     
  - name: sonarscanner
    image: 727646484463.dkr.ecr.us-east-1.amazonaws.com/docker-hub/kousik86/baseline-repository:sonar-scanner-cli 
    imagePullPolicy: IfNotPresent
    command:
    - cat
    tty: true
  - name: docker-scan
    image: 727646484463.dkr.ecr.us-east-1.amazonaws.com/docker-hub/kousik86/baseline-repository:grype-latest
    imagePullPolicy: IfNotPresent
    command:
    - cat
    tty: true
  - name: ceebasictools
    image: 727646484463.dkr.ecr.us-east-1.amazonaws.com/docker-hub/kousik86/baseline-repository:linux-basic-tools-latest
    imagePullPolicy: IfNotPresent
    command:
    - cat
    tty: true    
  - name: kube
    image: 727646484463.dkr.ecr.us-east-1.amazonaws.com/docker-hub/kousik86/baseline-repository:k8s-kubectl-latest
    imagePullPolicy: IfNotPresent
    command:
    - cat
    tty: true                               
  - name: kaniko
    image: gcr.io/kaniko-project/executor:debug
    command:
    - cat
    tty: true
    volumeMounts:
    - name: docker-config
      mountPath: /kaniko/.docker/         
    - name: ecr-secrets
      mountPath: /root/.aws/
  restartPolicy: Never        
  volumes:
  - name: docker-config
    configMap:
      name: docker-config 
  - name: ecr-secrets
    secret:
      secretName: ecr-secrets
  - name: sonarqube-token-gen
    persistentVolumeClaim:
      claimName: sonar-token
"""
        }
    }
triggers {
  GenericTrigger(
   genericVariables: [
    [key: 'ref', value: '$.ref'],
   ],

   token: 'rapid-chatbot-custom-token-pr',
   tokenCredentialId: '',
   printContributedVariables: true,
   printPostContent: true,
   silentResponse: false,
   regexpFilterText: '$ref',
   regexpFilterExpression: 'refs/heads/main',
  )
}
    stages {
        stage('load Groovy') {            
            steps {
                dir ("${WORKSPACE}") {
                    sh '''
                    ls -la
                    '''
                    load "${environmentFileName}"
                }
            }
        }
        stage('Sonar Token Generate') {
            steps { 
                dir ("${WORKSPACE}") {
                    container('jq') {
                        script {
                           sonarToken = sh (script: "cat /tmp/api-token.json | jq -r '.token'", returnStdout: true).trim()
			   echo "${sonarToken}"
                        }
                    }
                }  
            }
        }
        stage('Run Unit Tests') {
            steps {
                dir ("${WORKSPACE}") {
                    script {
                        if (env.framework == 'python' && env.unitTest == "true") {
                            container('python') {
                                sh """
                                    echo "${WORKSPACE}"
                                    export KEYCLOAK_SERVER_URL=localhost
                                    export KEYCLOAK_REALM=realm 
                                    export KEYCLOAK_CLIENT_ID=id
                                    export KEYCLOAK_VERIFY=verify
                                    export RDS_PORT=1234 
                                    export RDS_HOSTNAME=localhost 
                                    export RDS_USERNAME=username 
                                    export RDS_PASSWORD=password 
                                    export RDS_DBNAME=db
                                    pip install -r requirements.txt
                                    pip install --upgrade pytest-flask
                                    pip install --upgrade pytest-cov
                                    export PYTHONPATH=$(pwd)
                                    pytest --cov=. --cov-report xml --junitxml=result.xml
                                    coverage report
                                    coverage xml
                                    ls
                                """
                                junit 'result.xml'
                            }
                        }      
                    }
                }
            }
        }

        stage('Run SCA') {
            steps {
                catchError(buildResult: 'SUCCESS', stageResult: 'FAILURE') { 
                    dir ("${WORKSPACE}") {
                        echo "Run static code analysis"
                        withSonarQubeEnv('SonarQube') {
                            script {
                                container('sonarscanner') {
                                            buildVersion = sh (script: "echo ${env.build_version}", returnStdout: true).trim()
                                            projectKey = sh (script: "echo ${env.ApplicationName}| tr '[:upper:]' '[:lower:]'", returnStdout: true).trim()
                                            sh (script: """
                                                sed -i 's|projectKey_update_here|${projectKey}|g' sonar-project.properties
                                                sed -i 's|projectName_update_here|${projectKey}|g' sonar-project.properties
                                                sed -i 's|loginKey_update_here|${sonarToken}|g' sonar-project.properties
                                                sed -i 's|sonarUrl_update_here|${params.sonarURL}|g' sonar-project.properties
                                            """, returnStdout: true)
                                            sh "sonar-scanner -Dproject.settings=sonar-project.properties"
                                        }
                            }
                        }
                    }
                }
             }
         }

        // stage("Enforce SCA Quality Gates") {
        //     steps {
        //         script {
        //             container('sonarscanner') {
        //                 def qg = waitForQualityGate() 
        //                 echo "${qg.status}"
        //                 echo "${qg}"
        //                 if (qg.status != 'OK') {
        //                   error "Pipeline aborted due to quality gate failure: ${qg.status}"
        //                 }
        //             }
        //         }
        //     }
        // } 
        
        // stage("Enforce SCA Quality Gates"){
        //     steps {
        //         timeout(time: 10, unit: 'MINUTES') {
        //             script{
        //                 def qg = waitForQualityGate()
        //                 if (qg.status != 'OK') {
        //                     error "Pipeline aborted due to quality gate failure: ${qg.status}"
        //                 }
        //             }
        //         } 
        //     }
        // }
        stage('Build & Push Docker Image') {            
            steps {
                dir ("${WORKSPACE}") {  
                    script {
                        container('ceebasictools') {
                            sh (script: """
                               sed -i "s|Set_Version|${env.build_version}|g" Dockerfile
                            """, returnStdout: true)                            
                        }
                        container('kaniko') {
                            sh "mkdir build-image/"
                            sh "/kaniko/executor -f `pwd`/Dockerfile -c `pwd` --insecure --skip-tls-verify --cache=true --destination=${params.ecrRepoURL}:${env.ApplicationName}-${env.build_version} --tar-path build-image/image.tar --context ."
                        }
                    } 
                }
            }
        }

        stage('Scan Docker Image via Grype') {            
            steps {
                dir ("${WORKSPACE}") {  
                    script {
                        container('docker-scan') {
                             sh "grype docker-archive:build-image/image.tar --scope all-layers --add-cpes-if-none -o json > grype-report.json"
                             archiveArtifacts artifacts: "grype-report.json"
                         }
                     } 
                 }
             }
         }


//         stage('Scan Docker Image') {            
//             steps {
//                 dir ("${WORKSPACE}") {  
//                     script {
//                         container('docker-scan') {
//                             sh "grype ${params.ecrRepoURL}:${env.ApplicationName}-${env.build_version} --scope all-layers --add-cpes-if-none > ${env.ApplicationName}-${env.build_version}-scan-report.txt"
// 			    sh "echo Open ${env.ApplicationName}-${env.build_version}-scan-report.txt The Artifect For Docker Scan Result!"
// 			    archiveArtifacts artifacts: "${env.ApplicationName}-${env.build_version}-scan-report.txt"
//                         }
//                     } 
//                 }
//             }
//         }
/*        stage('Push Docker Image To ECR Repository') {           
            steps { 
              dir ("${WORKSPACE}") {
                  script {
                      container('kaniko') {
                      sh "/kaniko/executor -f `pwd`/Dockerfile -c `pwd` --insecure --skip-tls-verify --cache=true --destination=${env.RepositoryName}:${env.ApplicationName}-${env.build_version}"
                      }
                  }
              }  
            }
        }
*/	    
	// stage('Scan Docker Image') {
    //         steps { 
    //             script {
	// 		        withCredentials([usernamePassword(credentialsId: 'AnchoreCrd', passwordVariable: 'pass', usernameVariable: 'user')]) {
	// 	  		        container('anchore-scan') {
	// 				        sh """
	// 		   		            export ANCHORE_CLI_URL=${env.ANCHORE_API_URL}
    //                        		export ANCHORE_CLI_USER=${user}
	// 				            export ANCHORE_CLI_PASS=${pass}
    //                             repoCheck=\$(anchore-cli registry list | grep -i ${params.ecrRepoURL} | awk '{print \$1}')
    //                             echo \$repoCheck
    //                             if [ -z "\$repoCheck" ]
    //                             then
    //                                 anchore-cli registry add ${params.ecrRepoURL} awsauto awsauto --registry-type=awsecr
    //                             else
    //                                 echo "\$repoCheck Already Added"
    //                             fi
	// 				        """
	// 	  		        }
	// 		        }
	// 		        sh "echo ${params.ecrRepoURL}:${env.ApplicationName}-${env.build_version} > anchore_images"
    //                 anchore name: 'anchore_images', bailOnFail: false, engineRetries: '800', forceAnalyze: true 	
    //             }
    //         }
        // }
	    
        stage('Deploy Application In K8S Cluster') {
            steps { 
               script {
                dir ("${WORKSPACE}") {
                    container('kube') {
                        namespace1 = namespaces.replace("[", "[\"")
                        namespace2 = namespace1.replace("]", "\"]")
                        namespace3 = namespace2.replace(",", "\",\"")
                        writeFile(file: "namespace.groovy", text: "env_namespaces = $namespace3")
                        domain1 = domains.replace("[", "[\"")
                        domain2 = domain1.replace("]", "\"]")
                        domain3 = domain2.replace(",", "\",\"")
                        writeFile(file: "domain.groovy", text: "env_domain = $domain3")
                        clientid1 = clientid.replace("[", "[\"")
                        clientid2 = clientid1.replace("]", "\"]")
                        clientid3 = clientid2.replace(",", "\",\"")
                        writeFile(file: "clientid.groovy", text: "env_clientid = $clientid3")
                        sh """
                        cat namespace.groovy
                        cat domain.groovy
                        """
                        def namespaces = load "namespace.groovy"
                        if (namespaces instanceof String) {
                            def jsonSlurper = new JsonSlurper()
                            namespaces = jsonSlurper.parseText(namespaces)
                        }
                        namespaces = namespaces.collect { it.trim() }

                        def domains = load "domain.groovy"
                        if (domains instanceof String) {
                            def jsonSlurper = new JsonSlurper()
                            domains = jsonSlurper.parseText(domains)
                        }
                        domains = domains.collect { it.trim() } 

                        def clientid = load "clientid.groovy"
                        clientid  = clientid.collect { it.trim() }
                        if (clientid instanceof String) {
                            def jsonSlurper = new JsonSlurper()
                            clientid = jsonSlurper.parseText(clientid)
                        }
                        clientid = clientid.collect { it.trim() } 

                        def repoName = repo_name.toLowerCase()
                        def sortedDomainList = []
                        domains.eachWithIndex { domain, index ->
                            if (domain.contains(repoName)) {
                                println("Domain contains repoName: ${repoName} -> ${domain}")
                                sortedDomainList.add(domain)
                            }
                        }
                        println(sortedDomainList)
                        sortedDomainList = sortedDomainList.collect { it.trim() }
                        println "Trimmed sortedDomainList: ${sortedDomainList} "
                        sh (script: """
                            sed -i "s|repository_name_update_here|${params.ecrRepoURL}|g" ${K8sDeploymentFiles}
                            sed -i "s|image_tag_update_here|${env.ApplicationName}-${env.build_version}|g" ${K8sDeploymentFiles}
                            sed -i "s|base_domain|${params.baseDomain}|g" ${K8sDeploymentFiles}
                            sed -i "s|keycloakURL|${params.keycloakURL}|g" ${K8sDeploymentFiles}
                            sed -i "s|update_rds_port|${params.rds_port}|g" ${K8sDeploymentFiles}
                            sed -i "s|update_rds_password|${params.rds_password}|g" ${K8sDeploymentFiles}
                            sed -i "s|update_rds_hostname|${params.rds_hostname}|g" ${K8sDeploymentFiles}
                            sed -i "s|update_rds_username|${params.rds_username}|g" ${K8sDeploymentFiles}
                            sed -i "s|update_rds_dbname|${params.rds_dbname}|g" ${K8sDeploymentFiles}
                            """, returnStdout: true)
                        // ----------------------------------------
                        // env_namespaces.eachWithIndex { item, index ->
                        //     sh (script: """
                        //        sed -i "s|domain_update_here|${sortedDomainList[index].trim()}|g" ${K8sDeploymentFiles}
                        //        sed -i "s|update_keycloak_client_id|${env_clientid[index].trim()}|g" ${K8sDeploymentFiles}
                        //        cat k8s-deployment.yaml >> output.txt
                        //        kubectl apply -f ${K8sDeploymentFiles} -n ${env_namespaces[index]} --validate=false
                        //        kubectl rollout restart deploy nginx-app -n ${env_namespaces[index]}

                        //        sed -i "s|${sortedDomainList[index].trim()}|domain_update_here|g" ${K8sDeploymentFiles}
                        //        sed -i "s|${env_clientid[index].trim()}|update_keycloak_client_id|g" ${K8sDeploymentFiles}
                        //        cat k8s-deployment.yaml >> output.txt
                        //        echo "${env_namespaces[index].trim()}" >> output.txt
                        //        """, returnStdout: true) 
                        // }
                        // ------------------------------------------
                        // Iterating over namespaces with index and matching domains
                        namespaces.eachWithIndex { namespace, index ->
                            sh """
                            sed -i "s|cluster_name_update_here|${params.clusterName}|g" ${K8sDeploymentFiles}
                            sed -i "s|namespace_update_here|${namespace}|g" ${K8sDeploymentFiles}
                            """
                            def matchingDomain = sortedDomainList.find { it.contains(namespace) }
                            if (matchingDomain) {
                                println("Namespace: ${namespace}, Index: ${index}, Matching Domain: ${matchingDomain}")
                                // Replace domain_update_here with the matching domain
                                sh """
                                    sed -i "s|domain_update_here|${matchingDomain}|g" ${K8sDeploymentFiles}
                                """
                            } else {
                                println("Namespace: ${namespace}, Index: ${index}, Matching Domain: No matching domain")
                                sh """
                                    sed -i "s|domain_update_here|${matchingDomain}|g" ${K8sDeploymentFiles}
                                """
                            }
                            def matchingClientId = clientid.find { it.contains(namespace) }
                            if (matchingClientId) {
                                //println("Namespace: ${namespace}, Index: ${index}, Matching Client ID: ${matchingClientId}")
                                 sh """
                                    sed -i "s|update_keycloak_client_id|${matchingClientId}|g" ${K8sDeploymentFiles}
                                """
                            } else {
                                //println("Namespace: ${namespace}, Index: ${index}, Matching Domain: No matching domain")
                                 println("Namespace: ${namespace}, Index: ${index}, Matching Domain: No matching clientId")
                                sh """
                                    sed -i "s|update_keycloak_client_id|${matchingClientId}|g" ${K8sDeploymentFiles}
                                """
                            }
                            sh """
                                cat k8s-deployment.yaml >> output.txt
                                kubectl apply -f ${K8sDeploymentFiles} -n ${namespace} --validate=false
                                kubectl rollout restart deploy nginx-app -n ${namespace}

                                sed -i "s|${matchingDomain}|domain_update_here|g" ${K8sDeploymentFiles}
                                sed -i "s|${matchingClientId}|update_keycloak_client_id|g" ${K8sDeploymentFiles}
                                sed -i "s|${params.clusterName}|cluster_name_update_here|g" ${K8sDeploymentFiles}
                                sed -i "s|${namespace}|namespace_update_here|g" ${K8sDeploymentFiles}
                                cat k8s-deployment.yaml >> output.txt
                                echo "${namespace}" >> output.txt

                            """
                        }

                        sh """
                        ls -la
                        cat output.txt
                        """
                    }
                }
            }
        }
    }
}    

	
    post { 
        always {
        recordIssues(
          tools: [grype()],
          aggregatingResults: true,
                      // failedNewAll: 100, //fail if >=1 new issues
                      // failedTotalHigh: 100, //fail if >=20 HIGHs
                      // failedTotalAll : 200, //fail if >=100 issues in total
                      filters: [
                      excludeType('CVE-2023-2976'),
                      excludeType('CVE-2012-17488'),
                      ],
                      //failOnError: true
                      )
        }
    }
}
