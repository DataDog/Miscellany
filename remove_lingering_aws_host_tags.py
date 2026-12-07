
# This is a tool for removing AWS host-level tags from your infrastructure in
# datadog. It is intended for users who have removed their EC2 instances from
# their AWS integration and if they no longer want to see AWS tags associated
# with the hosts that still run datadog-agents.

#standard libraries
import json

# 3rd Party
import requests

# Input Variables
API_KEY = 'YOUR_API_KEY_HERE'
APPLICATION_KEY = 'YOUR_APPLICATION_KEY_HERE'
TAG_SOURCE = 'Amazon Web Services'  # Can also be set to 'Users', 'Chef', or
                                    # or other source values.
                                    # See : https://docs.datadoghq.com/integrations/faq/list-of-api-source-attribute-value/
SITE = 'US1' # US1, US3, US5, EU1, US1-FED, AP1. 
             # See: https://docs.datadoghq.com/getting_started/site/ 
REMOVE_FROM_ALL_HOSTS = False  # change to true to remove from all hosts
                               # be careful not to remove tags you want to keep!
HOSTS = [  # if not all, specify what hosts you want to delete tags from
    'host_name'
]

# constants
SITES = {
    'US1': 'datadoghq.com',
    'US3': 'us3.datadoghq.com',
    'US5': 'us5.datadoghq.com',
    'EU1': 'datadoghq.eu',
    'US1-FED': 'ddog-gov.com',
    'AP1': 'ap1.datadoghq.com',
}

# functions
def remove_host_tags_by_source(hostname, source, session):
    remove_endpt = 'https://app.{}/api/v1/tags/hosts/{}'.format(SITES.get(SITE, SITES['US1']), hostname)
    session.params['source'] = source
    res = session.request(
        method='DELETE', url=remove_endpt, params=session.params
    )
    print('removed %s tags from %s with response: %s' % (TAG_SOURCE, hostname, res))


# main
s = requests.session()

s.headers.update({
    'DD-API-KEY': API_KEY,
    'DD-APPLICATION-KEY': APPLICATION_KEY
})
s.params = {}

if REMOVE_FROM_ALL_HOSTS is True:
    # The hosts API returns at most 1,000 hosts per request, so page through them.
    # See: https://docs.datadoghq.com/api/latest/hosts/get-all-hosts-for-your-organization/
    hosts_endpt = 'https://app.{}/api/v1/hosts'.format(SITES.get(SITE, SITES['US1']))
    page_size = 1000
    start = 0
    while True:
        hosts_content = s.request(
            method='GET', url=hosts_endpt,
            params={'start': start, 'count': page_size, 'sort_field': 'name', 'sort_dir': 'asc'}
        ).text
        hosts_json = json.loads(hosts_content)

        # if 'errors' in hosts_json:
        #     print(hosts_json)
        # else:
        host_list = hosts_json.get('host_list', [])
        for host in host_list:
            host_name = host['host_name']
            if TAG_SOURCE.lower() in set(s.lower() for s in host['tags_by_source']):
                remove_host_tags_by_source(host_name, TAG_SOURCE, s)
            else:
                print("no %s tags in %s, skipping." % (TAG_SOURCE, host_name))
        if len(host_list) < page_size:
            break
        start += page_size

else:
    for host in HOSTS:
        remove_host_tags_by_source(host, TAG_SOURCE, s)
