#!/usr/bin/python
import requests, json, csv, time

api_key = '<your API key>'
application_key = '<Your application key>'

# Returns up to 1,000 hosts that reported in the last 3 hours, the maximum for a single request.
# To list more hosts, page through the results with the start and count parameters:
# https://docs.datadoghq.com/api/latest/hosts/get-all-hosts-for-your-organization/
url = "https://app.datadoghq.com/api/v1/hosts"
headers = {'DD-API-KEY': api_key, 'DD-APPLICATION-KEY': application_key, 'Accept-Charset': 'UTF-8'}
params = {'from': int(time.time()) - 3 * 60 * 60, 'count': 1000, 'include_hosts_metadata': 'true'}
r = requests.get(url, headers=headers, params=params)

print("status:", r.status_code)

def get_host_agentVersion(data):
	host_agent = agent_version(data)
	with open ("host_agent_all.json",'w') as outfile:
		json.dump(host_agent, outfile)
	print("saved host_agent_all.json")

def agent_version(data):
	host_agent = []
	for hosts in data["host_list"]:
		if "agent_version" in hosts["meta"]:
			
			#if you want to get hosts that have the 5.10.1 version of the agent running on it. 
			#please uncomment L27 & L28 and comment out L29. 

			#if hosts["meta"]["agent_version"] == "5.10.1":
			#	host_agent.append({"host_name": hosts["host_name"],"agent_version": hosts["meta"]["agent_version"]})
			host_agent.append({"host_name": hosts["host_name"],"agent_version": hosts["meta"]["agent_version"]})
	
	print("extract host and agent version")
	return host_agent	

if r.status_code == 200:
	data = r.json()
	with open ("JSON_API_permalink.json",'w') as outfile:
		json.dump(r.json(), outfile)
	print("saved JSON_API_permalink.json")
	get_host_agentVersion(data)
