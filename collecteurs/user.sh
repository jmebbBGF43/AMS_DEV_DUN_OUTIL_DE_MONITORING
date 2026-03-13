nb_users=$(who | wc -l)

if [ "$nb_users" -gt 0 ]; then
    	echo "- Liste des utilisateurs :"
    	echo ""
	who --heading
else
    	echo "- Aucun utilisateur n'est actuellement connecté."
fi
echo "- Nombre d'utilisateurs connectés : $nb_users"
